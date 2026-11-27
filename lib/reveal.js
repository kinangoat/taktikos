(()=>{const els=[...document.querySelectorAll('.rv')];const rm=matchMedia('(prefers-reduced-motion: reduce)').matches;
if(rm||!('IntersectionObserver' in window)){els.forEach(e=>e.classList.add('in'));return}
const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){const d=+(e.target.dataset.d||0);setTimeout(()=>e.target.classList.add('in'),d);io.unobserve(e.target)}}),{rootMargin:'0px 0px -8% 0px'});
els.forEach(e=>io.observe(e))})();
