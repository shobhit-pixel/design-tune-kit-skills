/* Use only timestamps from original, licensed or user-provided sound.
   The media element is the clock; the UI does not accumulate timing drift. */
export function connectCues(media, cues, render) {
  let raf = 0, previous = -2, disposed = false;
  const draw = () => {
    if (disposed) return;
    const t = media.currentTime;
    let i = -1;
    while (i + 1 < cues.length && cues[i + 1] <= t) i++;
    if (i !== previous) { render(i, t); previous = i; }
  };
  const loop = () => { draw(); raf = requestAnimationFrame(loop); };
  const play = () => { if (!raf) raf = requestAnimationFrame(loop); };
  const stop = () => { cancelAnimationFrame(raf); raf = 0; draw(); };
  for (const event of ['pause','ended']) media.addEventListener(event, stop);
  for (const event of ['seeking','seeked','timeupdate']) media.addEventListener(event, draw);
  media.addEventListener('play', play);
  draw(); if (!media.paused) play();
  return () => { disposed=true;cancelAnimationFrame(raf);
    for (const event of ['pause','ended']) media.removeEventListener(event,stop);
    for (const event of ['seeking','seeked','timeupdate']) media.removeEventListener(event,draw);
    media.removeEventListener('play',play); };
}
