/* Install and verify current GSAP package terms before use. */
import gsap from 'gsap';
import { ScrollTrigger } from 'gsap/ScrollTrigger';
gsap.registerPlugin(ScrollTrigger);
export function mountStory(root) {
  const mm = gsap.matchMedia();
  mm.add('(min-width: 900px) and (prefers-reduced-motion: no-preference)', () => {
    root.querySelectorAll('[data-story-image]').forEach(el => {
      gsap.fromTo(el,{y:24},{y:0,ease:'none',scrollTrigger:{
        trigger:el,start:'top bottom',end:'top 55%',scrub:true,invalidateOnRefresh:true
      }});
    });
  });
  return () => mm.revert(); // use on route teardown
}
