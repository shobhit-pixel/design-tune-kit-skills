"""Bounded, local-first project design analysis. Never executes or edits project code."""
from __future__ import annotations
import hashlib,json,os,re,stat
from bisect import bisect_right
from collections import Counter,defaultdict
from pathlib import Path, PurePosixPath
from typing import Literal
from pydantic import Field, field_validator, model_validator
from .models import StrictModel

MAX_FILES=64
MAX_FILE_CHARS=32000
MAX_TOTAL_CHARS=320000
MAX_WALK=12000
DENIED_DIRS={".git",".svn",".hg","node_modules","vendor","dist","build","coverage",".next",".nuxt",".output",".venv","venv","__pycache__","public/uploads","uploads","secrets","credentials","private","server","api","backend","migrations","database","db","test-results",".cache",".turbo",".idea",".vscode"}
ALLOW_SUFFIX={".css",".scss",".sass",".less",".html",".htm",".jsx",".tsx",".vue",".svelte",".astro",".js",".ts",".mjs",".cjs",".json"}
SECRET_PART=re.compile(r"(^|[._-])(env|secret|secrets|credentials|credential|password|private|token|tokens-secret|key|keys|auth|session|cookie|cert|certificates)([._-]|$)",re.I)
CONFIG_NAMES={"package.json","components.json","design-tokens.json","tokens.json","theme.json","tailwind.config.js","tailwind.config.ts","tailwind.config.cjs","tailwind.config.mjs","vite.config.js","vite.config.ts","next.config.js","next.config.mjs","next.config.ts","astro.config.mjs","nuxt.config.ts","svelte.config.js"}
MOTION_LIBS=("motion","framer-motion","gsap","@gsap/react","react-spring","@react-spring/web","animejs","lenis","@studio-freight/lenis","@rive-app/react-canvas","lottie-web","lottie-react","three","@react-three/fiber","@react-three/drei","@babylonjs/core","@motionone/dom","motion-v","@vueuse/motion","@formkit/auto-animate")
STYLE_LIBS=("tailwindcss","@tailwindcss/vite","@tailwindcss/postcss","@mui/material","@mantine/core","antd","@radix-ui/themes","@radix-ui/react-dialog","@headlessui/react","react-aria-components","@react-aria/button","bootstrap","daisyui","styled-components","@emotion/react","sass","less","unocss","@unocss/vite","@base-ui/react","@chakra-ui/react","tw-animate-css","tailwindcss-animate","@stitches/react","@vanilla-extract/css","@linaria/core","@pandacss/dev","styled-jsx")
SAFE_VALUE=re.compile(r'''^[a-zA-Z0-9#%,.()\s'"+\-*/:]+$''')
CSS_VAR=re.compile(r"(--[\w-]{1,70})\s{0,20}:\s{0,20}([^;{}\s][^;{}\n]{0,119})\s{0,20}(?:;|(?=\}))")
COLOR=re.compile(r"(?<![\w-])#[0-9a-fA-F]{3,8}(?![\w-])|\b(?:rgb|rgba|hsl|hsla|oklch|oklab|lab|lch)\([^()]{1,70}\)",re.I)
DECL=re.compile(r"\b(font-family|font-size|font-weight|line-height|letter-spacing|padding(?:-[\w-]{1,30})?|margin(?:-[\w-]{1,30})?|gap|row-gap|column-gap|border-radius|box-shadow|max-width|width|transition-duration|animation-duration|transition-timing-function|animation-timing-function)\s{0,20}:\s{0,20}([^;{}\n]{1,100})",re.I)
MEDIA=re.compile(r"@(?:media|container)\s{0,20}([^{}\n]{1,150})\{",re.I)
CLASSES=re.compile(r'''\b(?:className|class)\s*=\s*['"]([^'"]{1,500})['"]''')
# CSS written inside JavaScript: tagged templates, Angular component styles and style objects.
CSS_TEMPLATE=re.compile(r"(?:\bstyled(?:\.[A-Za-z]\w{0,30}|\([^()`]{0,80}\))(?:\.attrs\([^`]{0,160}\))?|\bcss|\bcreateGlobalStyle|\bkeyframes|\binjectGlobal|\bstyles\s{0,5}:\s{0,5}\[?)\s{0,5}(?:<[^`<>]{0,120}>)?\s{0,5}`([^`]*)`")
STYLE_OBJECT_HINT=re.compile(r"style=\{\{|\bsx=\{|\bstyled\(|createTheme|extendTheme|makeStyles|StyleSheet\.create|:style=|style:")
STYLE_PROPERTY=re.compile(r"""\b(color|backgroundColor|background|borderColor|borderRadius|fontFamily|fontSize|fontWeight|padding|margin|gap|boxShadow|transitionDuration)\s{0,5}:\s{0,5}(?:(['"])([^'"\n]{1,90})\2|(\d{1,4}(?:\.\d{1,3})?)(?![\w.%]))""")
DYNAMIC_STYLE=re.compile(r"(?:style|sx)=\{\{[^{}\n]{0,200}(?:\?|props\.|theme\.|\$\{)|:style=|\bstyle:[\w-]{1,30}=\{")
DESIGN_ROLES={
"color":re.compile(r"(?:color|background|foreground|primary|secondary|accent|muted|border|surface|brand|ring|destructive|success|warning|error|text|card)",re.I),
"typography":re.compile(r"(?:font|line-height|leading|tracking|text-size)",re.I),
"spacing":re.compile(r"(?:spacing|space|gap|padding|margin|gutter)",re.I),
"radius":re.compile(r"(?:radius|rounded)",re.I),
"shadow":re.compile(r"(?:shadow|elevation)",re.I),
"motion":re.compile(r"(?:motion|duration|easing|ease|transition|animation)",re.I),
"layout":re.compile(r"(?:width|container|breakpoint|screen)",re.I),
}
DARK_SELECTOR=re.compile(r"\.dark\b|data-theme[^{}]{0,40}dark|prefers-color-scheme\s{0,20}:\s{0,20}dark",re.I)
CORE_NAME=re.compile(r"primary|brand|accent|background|foreground|surface|--text",re.I)
MAX_DECLARED=1000

def dark_regions(text:str):
    """Return a lookup telling whether a position sits inside a dark-theme block (brace nesting)."""
    positions=[0];flags=[False];stack=[False];last=0
    for m in re.finditer(r"[{};]",text):
        if m.group()=="{":stack.append(stack[-1] or bool(DARK_SELECTOR.search(text[max(last,m.start()-200):m.start()])))
        elif m.group()=="}" and len(stack)>1:stack.pop()
        last=m.end();positions.append(last);flags.append(stack[-1])
    return lambda pos:flags[bisect_right(positions,pos)-1]

def is_link(path:str)->bool:
    """Symlink or Windows junction. Other reparse points (cloud-synced folders) are not links."""
    if os.path.islink(path):return True
    try:tag=getattr(os.lstat(path),"st_reparse_tag",0)
    except OSError:return True
    return tag!=0 and tag==getattr(stat,"IO_REPARSE_TAG_MOUNT_POINT",None)

def safe_path(path:str)->bool:
    if not path or len(path)>220 or "\\" in path or ":" in path or "\0" in path or path.startswith("/"):
        return False
    # Reject path traversal before PurePosixPath normalization.
    raw=path.split("/")
    if any(x in {"",".",".."} or x.startswith(".") or x.casefold() in DENIED_DIRS or SECRET_PART.search(x) for x in raw):
        return False
    p=PurePosixPath(path)
    if p.suffix.lower() not in ALLOW_SUFFIX:return False
    if p.suffix.lower()==".json":return p.name in CONFIG_NAMES
    return True

def bounded_value(value:str)->str|None:
    v=" ".join(value.strip().split())
    if not v or len(v)>100 or not SAFE_VALUE.fullmatch(v):return None
    if re.search(r"url\s*\(|data:|https?:|javascript:|password|secret|api[_ -]?key|[A-Za-z0-9_]{32,}",v,re.I):return None
    return v

def role(name:str,value:str)->str|None:
    n=name.lower()
    # semantic roles before broad names such as "text".
    for kind in ("motion","typography","spacing","radius","shadow","layout","color"):
        if DESIGN_ROLES[kind].search(n):return kind
    if COLOR.search(value):return "color"
    return None

class SnapshotFile(StrictModel):
    path:str=Field(min_length=1,max_length=220)
    content:str=Field(max_length=MAX_FILE_CHARS)
    @field_validator("path")
    @classmethod
    def validate_path(cls,v):
        if not safe_path(v):raise ValueError("Only eligible relative frontend/design paths; secrets and traversal excluded")
        return v

class ProjectSnapshot(StrictModel):
    files:list[SnapshotFile]=Field(min_length=1,max_length=MAX_FILES)
    label:str=Field(default="Existing project",min_length=1,max_length=80)
    scan_truncated:bool=False
    @model_validator(mode="after")
    def validate_bounds(self):
        if len({x.path.casefold() for x in self.files})!=len(self.files):raise ValueError("Duplicate paths")
        if sum(len(x.content) for x in self.files)>MAX_TOTAL_CHARS:raise ValueError("Snapshot exceeds total character budget")
        return self

class TokenSample(StrictModel):
    role:Literal["color","typography","spacing","radius","shadow","motion","layout"]
    name:str=Field(max_length=80)
    value:str=Field(max_length=100)
    paths:list[str]=Field(max_length=5)
    occurrences:int=Field(ge=1)
    source:Literal["declared-token","style-declaration","literal-color","utility-class","json-token"]
    theme:Literal["base","dark","unknown"]="unknown"

class ProjectProfile(StrictModel):
    schema_version:Literal["1.0"]="1.0"
    label:str=Field(max_length=80)
    fingerprint:str=Field(pattern=r"^[0-9a-f]{64}$")
    files_scanned:list[str]=Field(max_length=MAX_FILES)
    frameworks:list[str]=Field(max_length=12)
    styling:list[str]=Field(max_length=24)
    motion_libraries:list[str]=Field(max_length=20)
    design_tokens:list[TokenSample]=Field(max_length=80)
    utility_classes:list[str]=Field(max_length=30)
    breakpoints:list[str]=Field(max_length=20)
    component_candidates:list[str]=Field(max_length=24)
    route_candidates:list[str]=Field(max_length=24)
    signals:list[str]=Field(max_length=20)
    dark_mode_detected:bool
    reduced_motion_detected:bool
    confidence:Literal["low","medium","high"]
    limitations:list[str]=Field(max_length=12)
    inspection_needed:list[str]=Field(default_factory=list,max_length=8,description="What static analysis could not establish and the agent should inspect")
    declared_tokens:dict[str,str]=Field(default_factory=dict,max_length=MAX_DECLARED,description="theme|name to value digest for every declared token, used for drift comparison")
    verification_scripts:list[str]=Field(default_factory=list,max_length=12,description="package.json script names for build, test, lint and type checks")
    @model_validator(mode="after")
    def paths_are_bounded(self):
        all_paths=self.files_scanned+self.component_candidates+self.route_candidates+[p for t in self.design_tokens for p in t.paths]
        if any(not safe_path(p) for p in all_paths):raise ValueError("Profile contains ineligible path")
        if not set(self.component_candidates+self.route_candidates)<=set(self.files_scanned):raise ValueError("Candidate path outside snapshot")
        return self

class EnhancementRequest(StrictModel):
    goal:str=Field(min_length=3,max_length=800)
    target_paths:list[str]=Field(default_factory=list,max_length=16)
    mode:Literal["polish","redesign","motion-only","accessibility","performance"]="polish"
    intensity:Literal["subtle","balanced","expressive"]="balanced"
    allow_brand_changes:bool=False
    allow_new_dependencies:bool=False
    preserve_functionality:bool=True
    @field_validator("target_paths")
    @classmethod
    def valid_paths(cls,v):
        if any(not safe_path(p) for p in v):raise ValueError("Target paths must be eligible relative frontend files")
        if len(set(v))!=len(v):raise ValueError("Duplicate target paths")
        return v

class PlanStep(StrictModel):
    phase:str
    action:str
    candidate_paths:list[str]=Field(max_length=12)
    acceptance_checks:list[str]=Field(min_length=1,max_length=8)

class EnhancementPlan(StrictModel):
    goal:str
    baseline_fingerprint:str
    scope:str
    candidate_paths:list[str]
    design_strategy:str
    adopt_tokens:list[TokenSample]
    motion_strategy:str
    preserve:list[str]
    proposed_knowledge:list[str]
    risk_flags:list[str]
    steps:list[PlanStep]
    verification_checklist:list[str]
    next_action:str

class ProfileComparison(StrictModel):
    status:Literal["review-required","no-detected-structural-regressions"]
    before_fingerprint:str
    after_fingerprint:str
    warnings:list[str]
    token_changes:list[str]
    dependency_changes:list[str]
    files_added:list[str]
    files_not_in_after_snapshot:list[str]
    note:str

def _priority(path:str)->tuple[int,str]:
    p=PurePosixPath(path)
    if p.name=="package.json":return (0,path)
    if p.name in CONFIG_NAMES:return (1,path)
    if p.suffix.lower() in {".css",".scss",".sass",".less"}:
        return (2 if re.search(r"global|theme|token|index|app|style|base",p.name,re.I) else 3,path)
    if re.search(r"(?:app|layout|page|index|home|main|header|nav|hero|button|card|dashboard)\.",p.name,re.I):return (4,path)
    if p.suffix.lower() in {".tsx",".jsx",".vue",".svelte",".astro",".html",".htm"}:return (5,path)
    return (6,path)

def scan_local_project(root:Path)->ProjectSnapshot:
    """Read eligible bounded frontend files from an explicitly configured root.
    Do not follow symlinks, read .env, backend folders, binaries, or execute any code.
    """
    root=root.expanduser().resolve(strict=True)
    if not root.is_dir() or root==Path(root.anchor) or root==Path.home().resolve():
        raise ValueError("Choose a specific project directory, not a filesystem/home root")
    candidates=[]; walked=0; truncated=False
    for folder,dirs,files in os.walk(root,followlinks=False):
        dirs[:]=sorted(d for d in dirs if not d.startswith(".") and d.casefold() not in DENIED_DIRS and not SECRET_PART.search(d) and not is_link(os.path.join(folder,d)))
        for name in sorted(files):
            walked+=1
            if walked>MAX_WALK:truncated=True;break
            path=Path(folder)/name
            if path.is_symlink():continue
            rel=path.relative_to(root).as_posix()
            if safe_path(rel):candidates.append((rel,path))
        if truncated:break
    snapshots=[];total=0
    for rel,path in sorted(candidates,key=lambda x:_priority(x[0])):
        if len(snapshots)>=MAX_FILES or total>=MAX_TOTAL_CHARS:truncated=True;break
        try:
            if not path.resolve(strict=True).is_relative_to(root) or path.is_symlink() or not path.is_file():continue
            # Read bounded bytes rather than entire oversized source; skip binary.
            remaining=min(MAX_FILE_CHARS,MAX_TOTAL_CHARS-total)
            with path.open("rb") as f:raw=f.read(remaining*4+1)
            if b"\0" in raw:continue
            content=raw.decode("utf-8",errors="strict")
            if len(content)>remaining:content=content[:remaining];truncated=True
            if not content.strip():continue
            snapshots.append(SnapshotFile(path=rel,content=content));total+=len(content)
        except (OSError,UnicodeError,ValueError):continue
    if not snapshots:raise ValueError("No eligible frontend source files found in configured project")
    return ProjectSnapshot(label=root.name[:80] or "Project",files=snapshots,scan_truncated=truncated)

def analyze(snapshot:ProjectSnapshot)->ProjectProfile:
    deps=set();frameworks=[];styling=set();signals=set();motion=set();colors=Counter();classes=Counter();bases=set()
    records=defaultdict(lambda:{"paths":set(),"count":0})
    breakpoints=set();component_paths=[];route_paths=[];dark=False;reduced=False
    digest=hashlib.sha256();declared=defaultdict(set);scripts=set();dynamic_paths=[]
    def add(kind,name,value,path,source,theme="unknown"):
        v=bounded_value(value)
        if not v or not kind:return
        key=(kind,name[:80],v,source,theme)
        records[key]["paths"].add(path);records[key]["count"]+=1
    for file in sorted(snapshot.files,key=lambda x:x.path):
        path=file.path;text=file.content; p=PurePosixPath(path)
        digest.update(path.encode());digest.update(b"\0");digest.update(text.encode());digest.update(b"\0")
        if p.name=="package.json":
            try:
                data=json.loads(text)
                for key in ("dependencies","devDependencies"):
                    if isinstance(data.get(key),dict):deps.update(data[key].keys())
                if isinstance(data.get("scripts"),dict):scripts.update(n for n in data["scripts"] if re.fullmatch(r"(?:build|test|lint|typecheck|type-check|check|e2e)(?::[\w-]{1,30})?",n))
            except (ValueError,AttributeError,RecursionError):signals.add("Package manifest incomplete or invalid")
            continue
        if p.name=="components.json":styling.add("shadcn/ui configuration")
        if re.search(r"@tailwind\s|@theme\s|tailwindcss",text) and p.suffix.lower() in {".css",".scss",".sass",".less"}:styling.add("Tailwind CSS directives")
        if re.search(r"(?:^|[._-])(?:theme|tokens|tailwind)(?:[._-]|$)",p.name,re.I) and p.suffix in {".js",".ts",".mjs",".cjs"}:
            # Literal config evidence only; no JS evaluation or inferred computed values.
            for m in re.finditer(r"""(?:['"])?([A-Za-z][\w-]{1,65})(?:['"])?\s*:\s*(['"])([^'"\n]{1,90})\2""",text):
                name,_,value=m.groups()
                k=role(name,value)
                if k and (COLOR.search(value) or name.lower().startswith(("font","radius","spacing","shadow","duration","ease"))):
                    add(k,name,value,path,"style-declaration")
        if p.suffix in {".css",".scss",".sass",".less"} or "<style" in text:
            is_dark=dark_regions(text)
            for m in CSS_VAR.finditer(text):
                name,value=m.groups()
                # Enclosing selectors are only a heuristic, no CSS cascade computation.
                theme="dark" if is_dark(m.start()) else "base"
                declared[f"{theme}|{name}"].add(" ".join(value.split()))
                add(role(name,value),name,value,path,"declared-token",theme)
            for m in DECL.finditer(text):
                name,value=m.groups();add(role(name,value),name.lower(),value,path,"style-declaration")
            for m in COLOR.finditer(text):
                v=m.group();add("color","literal-color",v,path,"literal-color")
            for m in MEDIA.finditer(text):
                val=bounded_value(m.group(1))
                if val:breakpoints.add(val)
            if "@theme" in text:styling.add("Tailwind CSS @theme")
        if p.name in {"tokens.json","design-tokens.json","theme.json"}:
            try:
                def visit(obj,prefix="",depth=0):
                    if depth>5:return
                    if isinstance(obj,dict):
                        if "$value" in obj or "value" in obj:
                            v=obj.get("$value",obj.get("value"))
                            if isinstance(v,(str,int,float)):declared[f"unknown|{prefix[:80]}"].add(str(v));add(role(prefix,str(v)),prefix,str(v),path,"json-token")
                        else:
                            for k,v in list(obj.items())[:100]:visit(v,(prefix+"."+str(k)).strip("."),depth+1)
                    elif isinstance(obj,(str,int,float)):declared[f"unknown|{prefix[:80]}"].add(str(obj));add(role(prefix,str(obj)),prefix,str(obj),path,"json-token")
                visit(json.loads(text))
            except (ValueError,TypeError,RecursionError):signals.add("Design token file incomplete or invalid")
        if p.suffix.lower() in {".js",".jsx",".ts",".tsx",".vue",".svelte",".astro",".mjs"}:
            templates="\n".join(m.group(1) for m in CSS_TEMPLATE.finditer(text))
            if templates:
                signals.add("CSS-in-JS template styles");styling.add("CSS-in-JS (observed)")
                for m in CSS_VAR.finditer(templates):add(role(*m.groups()),m.group(1),m.group(2),path,"style-declaration")
                for m in DECL.finditer(templates):add(role(*m.groups()),m.group(1).lower(),m.group(2),path,"style-declaration")
                for m in COLOR.finditer(templates):add("color","literal-color",m.group(),path,"literal-color")
            if STYLE_OBJECT_HINT.search(text):
                found=False
                for m in STYLE_PROPERTY.finditer(text):
                    name,_,quoted,number=m.groups();kind=role(re.sub(r"(?<=[a-z])(?=[A-Z])","-",name).lower(),quoted or number or "")
                    if kind:add(kind,name,quoted or number,path,"style-declaration");found=True
                if found:signals.add("Inline or object styles")
            if "${" in templates or DYNAMIC_STYLE.search(text):dynamic_paths.append(path)
        for m in CLASSES.finditer(text):
            for c in m.group(1).split():
                if re.fullmatch(r"(?:[\w-]+:)*(?:bg|text|font|p[xytrbl]?|m[xytrbl]?|gap|rounded|shadow|max-w|duration|ease|animate|transition)-[\w-]+",c) and len(c)<60:classes[c]+=1
        if re.search(r"prefers-reduced-motion|useReducedMotion|reducedMotion\s*[:=]|motion-reduce:",text):reduced=True
        if re.search(r"prefers-color-scheme|data-theme[^\n]{0,80}dark|\.dark\s*\{|dark:",text):dark=True
        if re.search(r"\bdisplay\s*:\s*grid|\bgrid-cols-",text):signals.add("Grid layout")
        if re.search(r"\bdisplay\s*:\s*flex|\bflex\b",text):signals.add("Flex layout")
        if re.search(r"\b(?:transition|animation)\s*:|@keyframes",text):signals.add("Native CSS motion")
        if re.search(r"\b(?:useState|useEffect|useReducer)\b",text):signals.add("React state/hooks")
        if re.search(r"<(?:form|input|button)\b",text,re.I):signals.add("Form or interactive controls")
        if p.name in {"page.tsx","page.jsx","layout.tsx","layout.jsx","index.html","index.astro","index.vue","+page.svelte","+layout.svelte"} or "pages" in p.parts:route_paths.append(path)
        if p.suffix in {".jsx",".tsx",".vue",".svelte",".astro",".html",".htm"}:component_paths.append(path)
    for name,label in [("next","Next.js"),("react","React"),("vite","Vite"),("vue","Vue"),("nuxt","Nuxt"),("svelte","Svelte"),("@sveltejs/kit","SvelteKit"),("astro","Astro"),("@angular/core","Angular"),("solid-js","Solid"),("gatsby","Gatsby"),("react-native","React Native")]:
        if name in deps:frameworks.append(label)
    if not frameworks and any(PurePosixPath(f.path).suffix in {".html",".htm"} for f in snapshot.files):frameworks.append("HTML/CSS")
    if not frameworks and any(PurePosixPath(f.path).suffix in {".jsx",".tsx"} for f in snapshot.files):frameworks.append("JSX/TSX (framework unconfirmed)")
    for d in STYLE_LIBS:
        if d in deps:styling.add(d)
    if any(d.startswith("@radix-ui/react-") for d in deps):styling.add("Radix UI primitives")
    if classes:styling.add("Utility classes (observed)")
    motion.update(d for d in MOTION_LIBS if d in deps)
    # Prioritize explicit design variables above incidental CSS values, retain diversity by role.
    rank=lambda item:(0 if item[0][3] in {"declared-token","json-token"} else 1 if item[0][3]=="style-declaration" else 2,not CORE_NAME.search(item[0][1]),-len(item[1]["paths"]),-item[1]["count"],item[0][1],item[0][2])
    samples=[];per_role=Counter()
    for (kind,name,value,source,theme),v in sorted(records.items(),key=rank):
        if per_role[kind]>=(30 if source in {"declared-token","json-token"} else 14) or len(samples)>=80:continue
        samples.append(TokenSample(role=kind,name=name,value=value,source=source,theme=theme,paths=sorted(v["paths"])[:5],occurrences=v["count"]));per_role[kind]+=1
    inspect=[]
    if dynamic_paths:inspect.append("Styles computed at runtime; read computed values in the running app for: "+", ".join(dynamic_paths[:5]))
    generated=sorted(deps&{"@vanilla-extract/css","@pandacss/dev","@stitches/react","@linaria/core"})
    if generated:inspect.append("Build-time style system ("+", ".join(generated)+"): read its theme configuration and computed styles.")
    limited=[f for f in frameworks if f in {"Angular","Solid","React Native","Gatsby"}]
    if limited or not frameworks:inspect.append("Limited support for "+(", ".join(limited) or "an unrecognised stack")+": read components and styles directly before planning.")
    if not samples:inspect.append("No design tokens found statically; inspect the running interface.")
    limitations=["Static heuristic analysis only; does not resolve cascade, rendered contrast, runtime states, actual computed layout or callable behavior.","Do not treat file candidates as a complete route map or design token values as resolved CSS. Inspect actual rendered states before editing.","Only supplied or explicitly allowed bounded frontend text was inspected; no secrets, backend execution, or network access."]
    if snapshot.scan_truncated:limitations.append("Snapshot was truncated; inspect additional files in the host before editing.")
    if not frameworks:limitations.append("Framework not established; ask host to inspect package/build metadata.")
    if not samples:limitations.append("No reliable design tokens found; inspect computed styles or provide selected stylesheet/theme files.")
    if len(declared)>MAX_DECLARED:limitations.append("Too many declared tokens to compare them all; review token changes in the source diff.")
    token_digests={k:hashlib.sha256("\n".join(sorted(declared[k])).encode()).hexdigest()[:12] for k in sorted(declared)[:MAX_DECLARED]}
    explicit=sum(s.source in {"declared-token","json-token"} for s in samples)
    confidence="high" if explicit>=5 and frameworks else "medium" if samples or frameworks else "low"
    return ProjectProfile(label=snapshot.label,fingerprint=digest.hexdigest(),files_scanned=[f.path for f in snapshot.files],frameworks=frameworks,styling=sorted(styling)[:24],motion_libraries=sorted(motion),design_tokens=samples,utility_classes=[x for x,c in classes.most_common(30)],breakpoints=sorted(breakpoints)[:20],component_candidates=sorted(set(component_paths),key=_priority)[:24],route_candidates=sorted(set(route_paths),key=_priority)[:24],signals=sorted(signals)[:20],dark_mode_detected=dark,reduced_motion_detected=reduced,confidence=confidence,limitations=limitations,inspection_needed=inspect,declared_tokens=token_digests,verification_scripts=sorted(scripts)[:12])

def create_plan(profile:ProjectProfile,request:EnhancementRequest)->EnhancementPlan:
    if not request.preserve_functionality:
        raise ValueError("DesignTuneKit enhancement plans preserve functioning behavior; explicit feature redesign requires a separate product brief.")
    if request.mode=="motion-only" and request.allow_brand_changes:
        raise ValueError("Motion-only scope cannot authorize brand changes.")
    if request.target_paths:
        missing=set(request.target_paths)-set(profile.files_scanned)
        if missing:raise ValueError("Target files were not in the baseline snapshot; inspect them first.")
        paths=request.target_paths
    else:
        paths=sorted(set(profile.component_candidates+[p for p in profile.files_scanned if PurePosixPath(p).suffix in {".css",".scss",".sass",".less"}]),key=_priority)[:12]
    explicit=[t for t in profile.design_tokens if t.source in ("declared-token","json-token")]
    fallback=[t for t in profile.design_tokens if t.source=="style-declaration"]
    by_role=defaultdict(list)
    for t in (explicit or fallback):by_role[t.role].append(t)
    # Round-robin so a large palette cannot crowd out type, spacing, radius and motion tokens.
    tokens=[group[i] for i in range(80) for group in by_role.values() if i<len(group)][:24]
    strategy=("Preserve the existing semantic visual roles and reuse the actual observed token names. " if not request.allow_brand_changes else "An explicit brand-change permission permits a new palette/type direction; preserve semantic token interfaces and map old roles to new values. ")
    strategy+=("Prioritize a small scoped polish." if request.mode=="polish" else "Redesign presentation only, leaving logic and architecture intact." if request.mode=="redesign" else "Change only the requested motion or quality concerns.")
    if not tokens:strategy+=" No reliable tokens were extracted; inspect current rendered styles and ask before introducing foundations."
    if profile.frameworks or profile.styling:strategy+=f" Implement within the detected stack ({', '.join(profile.frameworks) or 'framework unconfirmed'}) using its existing styling and component tooling ({', '.join(profile.styling) or 'plain stylesheets'}); extend existing components instead of adding parallel ones."
    goal=request.goal.casefold()
    if any(x in goal for x in ("hero","landing","homepage","portfolio")):strategy+=" For the requested marketing/hero area, refine hierarchy, responsive media and primary action before decorative effects."
    if any(x in goal for x in ("dashboard","admin","table","app")):strategy+=" For application UI, keep density, data states, readable controls and existing navigation predictable."
    if any(x in goal for x in ("mobile","responsive","phone")):strategy+=" Focus on intrinsic layout, touch targets and existing breakpoints; verify narrow and intermediate widths."
    if any(x in goal for x in ("color","theme","palette","brand")):strategy+=" Audit actual light/dark computed colors and semantic token consumers before adjusting visual roles."
    if any(x in goal for x in ("animation","motion","parallax","scroll")):strategy+=" Scope motion to the requested component or scene; preserve actual scrolling and interaction semantics."
    motionlib=[s for s in ("motion","framer-motion","gsap","@gsap/react","@react-spring/web","react-spring","animejs","motion-v","@vueuse/motion","@formkit/auto-animate") if s in profile.motion_libraries]
    if request.mode in {"accessibility","performance"}:motion="Reduce expensive/decorative movement, retain meaningful feedback and verify reduced-motion alternatives."
    elif motionlib:motion=f"Reuse existing {motionlib[0]} if the target uses it; match timing/easing tokens and existing lifecycle, never add a duplicate animation stack."
    else:motion="Prefer CSS transitions/keyframes and native behavior. Introduce another dependency only if explicitly permitted and justified by measured need."
    if request.intensity=="expressive":motion+=" Add at most one purposeful signature effect after profiling; retain static and touch-safe variants."
    else:motion+=" Favor restrained, interruptible opacity/transform feedback; avoid scroll hijacking."
    if not profile.reduced_motion_detected:motion+=" No reduced-motion handling detected: implement a static/reduced alternative before enabling new motion."
    preserves=["Routes and navigation semantics","Backend/API requests, auth, data persistence and business logic","Form validation, loading/error/success states and keyboard interactions","Existing framework, build tooling, deployment settings and file organization","Existing content, user assets, SEO and accessibility semantics"]
    if not request.allow_brand_changes:preserves.append("Brand palette, type family, semantic token values and imagery identity")
    if not request.allow_new_dependencies:preserves.append("Dependency manifest and lockfile; no new libraries")
    knowledge=["existing-project-audit","design-adaptation-contract","design-tokens","responsive-grid","web-performance","reduced-motion"]
    if request.mode in {"motion-only","polish","redesign"}:
        knowledge+=["motion-compatibility","button-feedback","waapi-interruption"]
        if "gsap" in motionlib:knowledge.append("scroll-story-gsap")
        elif "motion" in motionlib or "framer-motion" in motionlib:knowledge.append("motion-spring")
    if request.mode=="accessibility":knowledge+=["accessible-dialog","semantic-form"]
    warnings=["Static profile is not a rendered or functional baseline. Host must inspect actual code and test target routes.","Do not change unrelated files, overwrite user changes, or rewrite backend logic."]
    if profile.confidence=="low":warnings.append("Low evidence confidence: obtain rendered and source context before choosing style changes.")
    warnings+=["Inspect before editing: "+item for item in profile.inspection_needed]
    if not paths:warnings.append("No concrete layout/component targets; host must identify scope before editing.")
    pathlist=paths[:12]
    scripts_note=f" Detected package scripts to run before and after: {', '.join(profile.verification_scripts)}." if profile.verification_scripts else ""
    checklist=["Run existing build, lint and relevant test suite before and after; record failures, do not hide regressions."+scripts_note,"Check actual target routes and primary user journeys, including forms, auth, navigation, and data states where applicable.","Compare desktop, tablet and mobile screenshots at equal viewports, theme states, and content.","Exercise keyboard focus, reduced motion, repeated interactions and touch; check contrast in rendered UI.","Inspect git diff and changed dependency manifests; verify scope and rollback plan.","Measure performance for expensive motion/media and test route cleanup."]
    steps=[
      PlanStep(phase="baseline",action="Inspect repo instructions, working tree, relevant routes and tests. Capture screenshots and functional outcomes before editing; retain user changes.",candidate_paths=pathlist,acceptance_checks=["Baseline route and functional behavior recorded","Known existing failures identified"]),
      PlanStep(phase="adapt",action=strategy+" Identify component variants and reuse existing spacing, radius, color, font and breakpoint tokens. Retrieve relevant recipes and review actual source before applying.",candidate_paths=pathlist,acceptance_checks=["Design choices tied to observed token roles","Layout and content priorities stay intact"]),
      PlanStep(phase="implement",action=motion+" Make a minimal reversible host-side patch in the selected files, keeping handlers/props/actions and existing route semantics.",candidate_paths=pathlist,acceptance_checks=["No unapproved dependency or architecture change","Same input/output and accessibility behavior","Reduced-motion and mobile variants"]),
      PlanStep(phase="verify",action="Rerun baseline checks and compare snapshots; review diff and actual before/after visual behavior. Restore or fix any regression. Report unknowns rather than claiming tests.",candidate_paths=pathlist,acceptance_checks=["No new confirmed functional regression","Actual evidence recorded for changes","No unrelated scope drift"])
    ]
    return EnhancementPlan(goal=request.goal,baseline_fingerprint=profile.fingerprint,scope=request.mode,candidate_paths=paths,design_strategy=strategy,adopt_tokens=tokens,motion_strategy=motion,preserve=preserves,proposed_knowledge=list(dict.fromkeys(knowledge)),risk_flags=warnings,steps=steps,verification_checklist=checklist,next_action="The connected coding agent applies the patch with its own authorized project tools. DesignTuneKit does not edit source or deploy. If important context is missing, request the smallest relevant snapshot or preview.")

def compare_profiles(before:ProjectProfile,after:ProjectProfile,request:EnhancementRequest)->ProfileComparison:
    warnings=[];changed=[];dep=[]
    bf=set(before.frameworks);af=set(after.frameworks)
    if bf-af:warnings.append("Framework evidence removed: "+", ".join(sorted(bf-af)))
    if af-bf:dep.append("New framework evidence: "+", ".join(sorted(af-bf)))
    for field in ("styling","motion_libraries"):
        b=set(getattr(before,field));a=set(getattr(after,field))
        added=a-b;removed=b-a
        if added:dep.append(f"Added {field}: "+", ".join(sorted(added)))
        if removed:dep.append(f"Removed {field}: "+", ".join(sorted(removed)))
    if dep and not request.allow_new_dependencies:warnings.append("Style/motion framework evidence changed; inspect manifest and lockfile before accepting.")
    def tokenmap(p):
        if p.declared_tokens:return {(k.partition("|")[2],k.partition("|")[0]):v for k,v in p.declared_tokens.items()}
        d=defaultdict(set)
        for t in p.design_tokens:
            if t.source in ("declared-token","json-token"):d[(t.name,t.theme)].add(t.value)
        return d
    b=tokenmap(before);a=tokenmap(after)
    for k in sorted(b):
        if k not in a:changed.append(f"{k[0]} ({k[1]}): absent from after snapshot")
        elif a[k]!=b[k]:changed.append(f"{k[0]} ({k[1]}): observed values changed")
    if changed and not request.allow_brand_changes:warnings.append("Declared token evidence changed or disappeared; verify whether authorized and whether snapshots cover the same files.")
    if before.reduced_motion_detected and not after.reduced_motion_detected:warnings.append("Reduced-motion handling no longer detected.")
    if before.dark_mode_detected and not after.dark_mode_detected:warnings.append("Dark-theme handling no longer detected.")
    missing_routes=sorted(set(before.route_candidates)-set(after.route_candidates))
    if missing_routes:warnings.append("Route candidates absent from after snapshot; inspect actual route map.")
    added=sorted(set(after.files_scanned)-set(before.files_scanned))
    missing=sorted(set(before.files_scanned)-set(after.files_scanned))
    if added or missing:warnings.append("Snapshot file sets differ; absence is not proof of deletion.")
    return ProfileComparison(status="review-required" if warnings else "no-detected-structural-regressions",before_fingerprint=before.fingerprint,after_fingerprint=after.fingerprint,warnings=warnings,token_changes=changed[:40],dependency_changes=dep,files_added=added,files_not_in_after_snapshot=missing,note="This is an evidence comparison, not a functional or visual test result. Verify runtime journeys, builds, contrast, interaction and actual diffs in the host.")
