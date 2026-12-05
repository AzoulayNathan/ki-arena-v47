
import {PROFILES} from './profiles.js';
const BASE=new URL('../../assets/v50/audio/',import.meta.url);
const active=new Set();let serial=0,current=null;
const file=name=>new URL(name,BASE).href;
function play(a){try{const q=a.play();if(q?.catch)q.catch(()=>{});}catch{}}
function audio(name,vol,loop=false){const a=new Audio(file(name));a.preload='auto';a.volume=vol;a.loop=loop;return a}
export function stopSfx(){for(const a of active){a.pause();a.src=''}active.clear()}
export function sfx(f,{speed=1,seed}={}){
 if(!PROFILES[f]||typeof Audio==='undefined')return false;
 const idx=Number.isFinite(seed)?(seed+serial++)%3:serial++%3;
 const a=audio(`${f}-${idx}.wav`,f==='low'?.34:f==='weapon'?.42:.62);
 a.playbackRate=Math.min(2.4,Math.max(1,speed));
 active.add(a);const end=()=>active.delete(a);a.onended=end;a.onerror=end;
 // A bounded queue prevents dozens of voices when replaying at ×8.
 while(active.size>8){const old=active.values().next().value;old.pause();active.delete(old)}
 play(a);return true;
}
export function soundtrack(scene='menu',act=0,{music=true,ambience=true}={}){
 if(current){current.stop();current=null}
 if(typeof Audio==='undefined')return {stop(){}};
 const i=((act%6)+6)%6, name=scene==='combat'?'combat'+i:['menu','map','rest','event','boss','victory','defeat'].includes(scene)?scene:'menu';
 const tracks=[];
 if(music)tracks.push(audio(`music-${name}.ogg`,scene==='combat'||scene==='boss'?.27:.22,true));
 if(ambience&&['map','combat','boss','event','rest'].includes(scene))tracks.push(audio(`ambience-${i}.ogg`,.15,true));
 const session={tracks,stop(){for(const a of tracks){a.pause();a.src=''}if(current===session)current=null},resume(){for(const a of tracks)if(a.paused)play(a)}};
 current=session;session.resume();return session;
}
export function resumeAudio(){current?.resume()}
