from __future__ import annotations
import json, re, sqlite3
from threading import RLock
from pathlib import Path
from collections import Counter
from datetime import date
from typing import Iterable
from .models import *
from .paths import ROOT, REPO_ROOT, read_json

MAX_PAGE = 12
STATUSES = ("pending","partially_reviewed","reviewed","inaccessible","restricted")

def tokens(q: str) -> list[str]:
    # Never pass user-controlled FTS operators or punctuation to SQLite.
    return list(dict.fromkeys(re.findall(r"[^\W_]+",q.casefold(),re.UNICODE)))[:16]

def bounded_page(offset,limit):
    if not isinstance(offset,int) or offset<0 or offset>100000:
        raise ValueError("offset must be between 0 and 100000")
    if not isinstance(limit,int) or not 1<=limit<=MAX_PAGE:
        raise ValueError(f"limit must be 1–{MAX_PAGE}")

def safe_example_path(example: Example) -> Path:
    target = (ROOT / example.path).resolve()
    base = (ROOT / "examples").resolve()
    if not target.is_relative_to(base) or not target.is_file():
        raise ValueError(f"Invalid example: {example.path}")
    if target.stat().st_size > 16000:
        raise ValueError(f"Example exceeds response size limit: {example.id}")
    return target

class NoSources:
    """The public edition ships no reference registry."""
    def load_sources(self):pass

try:
    from .research import ResearchSources as SourceProvider
except ModuleNotFoundError as error:
    if error.name!=f"{__package__}.research":raise
    SourceProvider=NoSources

class Repository(SourceProvider):
    def __init__(self, db_path: str | Path = ":memory:"):
        self.entries={}
        self.sources={}
        self.examples={}
        self.example_entries={}
        self._lock=RLock()
        self.load_sources()
        for path in sorted((ROOT/"knowledge").rglob("*.json")):
            entry=Entry.model_validate(read_json(path))
            if entry.id in self.entries:
                raise ValueError(f"Duplicate knowledge ID {entry.id}")
            self.entries[entry.id]=entry
        seen_titles=set()
        for entry in self.entries.values():
            if entry.title.casefold() in seen_titles:
                raise ValueError(f"Duplicate title: {entry.title}")
            seen_titles.add(entry.title.casefold())
            if set(entry.sources)-self.sources.keys():
                raise ValueError(f"Unknown sources for {entry.id}")
            if set(entry.related)-self.entries.keys() or entry.id in entry.related:
                raise ValueError(f"Invalid related entry links for {entry.id}")
            for ex in entry.examples:
                safe_example_path(ex)
                if ex.id in self.examples and self.examples[ex.id]!=ex:
                    raise ValueError(f"Example ID conflict: {ex.id}")
                self.examples[ex.id]=ex
                self.example_entries.setdefault(ex.id,[]).append(entry.id)
        self.db=sqlite3.connect(str(db_path),check_same_thread=False)
        self.db.row_factory=sqlite3.Row
        self.build_index()

    def build_index(self):
        with self.db:
            self.db.execute("DROP TABLE IF EXISTS knowledge_fts")
            self.db.execute("CREATE VIRTUAL TABLE knowledge_fts USING fts5(id UNINDEXED,title,tags,summary,body,tech, tokenize='unicode61 remove_diacritics 2')")
            for e in self.entries.values():
                self.db.execute("INSERT INTO knowledge_fts VALUES(?,?,?,?,?,?)",(e.id,e.title," ".join(e.tags),e.description," ".join([e.explanation,*e.steps,*e.use_cases,*e.industries,e.subcategory,*e.performance,*e.accessibility])," ".join(e.technologies)))
    def close(self):
        self.db.close()
    def provenance(self,entry: Entry) -> list[Source]:
        return [self.sources[s] for s in entry.sources]
    def detail(self,id: str) -> EntryDetail:
        if id not in self.entries:
            raise ValueError(f"Unknown knowledge ID: {id}")
        entry=self.entries[id]
        return EntryDetail(entry=entry,provenance=self.provenance(entry))
    def summary(self,entry: Entry) -> EntrySummary:
        # Source evidence is short but bound the discovery response to three references.
        return EntrySummary(id=entry.id,title=entry.title,category=entry.category,description=entry.description,tags=entry.tags,license=entry.license,verification=entry.verification,sources=[SourceBrief(id=s.id,name=s.name,url=s.url,status=s.status,license_status=s.license_status,last_verified=s.last_verified) for s in self.provenance(entry)[:3]])
    def search(self, query="", categories: Iterable[str]=(), tag="", technology="", license="", source_id="", verified_after="", limit=6, offset=0, examples_only=False) -> SearchPage:
        bounded_page(offset,limit)
        if len(query)>400:
            raise ValueError("Query is limited to 400 characters")
        if source_id and source_id not in self.sources:
            raise ValueError("Unknown source ID")
        cutoff=date.fromisoformat(verified_after) if verified_after else None
        terms=tokens(query)
        if query.strip() and not terms:
            ids=[]
        elif terms:
            expr=" OR ".join('"'+t+'"*' for t in terms)
            with self._lock:
                rows=self.db.execute("SELECT id, bm25(knowledge_fts,0,8,5,3,1,3) AS rank FROM knowledge_fts WHERE knowledge_fts MATCH ? ORDER BY rank,id",(expr,)).fetchall()
            ids=[r["id"] for r in rows]
        else:
            ids=sorted(self.entries)
        categories=set(categories)
        matches=[]
        for id in ids:
            e=self.entries[id]
            if categories and e.category not in categories: continue
            if tag and tag.casefold() not in {x.casefold() for x in e.tags}: continue
            if technology and technology.casefold() not in {x.casefold() for x in e.technologies}: continue
            if license and license.casefold()!=e.license.casefold(): continue
            if source_id and source_id not in e.sources: continue
            if cutoff and (e.last_verified is None or e.last_verified<cutoff): continue
            if examples_only and not e.examples: continue
            matches.append(e)
        total=len(matches)
        return SearchPage(total=total,offset=offset,limit=limit,next_offset=offset+limit if offset+limit<total else None,results=[self.summary(e) for e in matches[offset:offset+limit]])
    def related(self,id,limit=6,offset=0):
        bounded_page(offset,limit)
        e=self.detail(id).entry
        related=[self.entries[i] for i in e.related]
        total=len(related)
        return SearchPage(total=total,offset=offset,limit=limit,next_offset=offset+limit if offset+limit<total else None,results=[self.summary(x) for x in related[offset:offset+limit]])
    def source_search(self,query="",group="",status="",offset=0,limit=6):
        bounded_page(offset,limit)
        if status and status not in STATUSES: raise ValueError("Invalid status")
        terms=tokens(query)
        results=[]
        for s in self.sources.values():
            if status and s.status!=status:continue
            if group and group.casefold() not in s.group.casefold():continue
            note=getattr(self,"reference_notes",{}).get(s.id)
            hay=" ".join([s.name,s.description,s.group,str(s.url),*[e.summary for e in s.evidence],*([note.topic,note.adaptation] if note else [])]).casefold()
            score=sum(t in hay for t in terms)
            if terms and not score:continue
            results.append((score,s))
        results.sort(key=lambda pair:(-pair[0],pair[1].number or 9999,pair[1].id))
        total=len(results)
        return SourcePage(total=total,limit=limit,offset=offset,next_offset=offset+limit if offset+limit<total else None,results=[s for _,s in results[offset:offset+limit]])
    def example(self,id)->ExampleDetail:
        if id not in self.examples:raise ValueError("Unknown example ID")
        ex=self.examples[id]
        refs=list(dict.fromkeys(s for eid in self.example_entries[id] for s in self.entries[eid].sources))
        return ExampleDetail(id=id,path=ex.path,language=ex.language,license=ex.license,code=safe_example_path(ex).read_text(encoding="utf-8"),entry_ids=self.example_entries[id],provenance=[self.sources[s] for s in refs])
