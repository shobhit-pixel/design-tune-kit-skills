/* Supply a static poster in the surrounding HTML. Dependency: three. */
import * as THREE from 'three';
export function mountScene(host) {
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) return () => {};
  let renderer;
  try { renderer=new THREE.WebGLRenderer({antialias:true,alpha:true}); }
  catch { return () => {}; }
  const scene=new THREE.Scene();
  const camera=new THREE.PerspectiveCamera(45,1,.1,100);
  camera.position.set(0,0,4);
  const geometry=new THREE.IcosahedronGeometry(.9,1);
  const material=new THREE.MeshNormalMaterial();
  const mesh=new THREE.Mesh(geometry,material);
  scene.add(mesh);
  host.append(renderer.domElement);
  renderer.domElement.setAttribute('aria-hidden','true');
  renderer.setPixelRatio(Math.min(devicePixelRatio,1.5));
  const resize=()=>{
    const w=Math.max(1,host.clientWidth),h=Math.max(1,host.clientHeight);
    renderer.setSize(w,h,false);camera.aspect=w/h;camera.updateProjectionMatrix();
    renderer.render(scene,camera);
  };
  const observer=new ResizeObserver(resize);observer.observe(host);
  let visible=false,raf=0,last=0,disposed=false;
  const frame=(t)=>{
    if(!visible||disposed){raf=0;return}
    const dt=last?Math.min((t-last)/1000,.05):0;last=t;
    mesh.rotation.y+=dt*.3;renderer.render(scene,camera);
    raf=requestAnimationFrame(frame);
  };
  const intersection=new IntersectionObserver(([e])=>{
    visible=e.isIntersecting;
    if(visible&&!raf){last=0;raf=requestAnimationFrame(frame)}
    else if(!visible&&raf){cancelAnimationFrame(raf);raf=0}
  });
  intersection.observe(host);resize();
  return ()=>{disposed=true;cancelAnimationFrame(raf);observer.disconnect();
    intersection.disconnect();geometry.dispose();material.dispose();renderer.dispose();
    renderer.domElement.remove();};
}
