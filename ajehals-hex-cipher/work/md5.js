function md5(str){
  const bytes=new TextEncoder().encode(str), n=bytes.length, nblk=((n+8)>>6)+1;
  const M=new Uint32Array(nblk*16);
  for(let i=0;i<n;i++) M[i>>2]|=bytes[i]<<((i%4)*8);
  M[n>>2]|=0x80<<((n%4)*8);
  M[nblk*16-2]=(n*8)>>>0; M[nblk*16-1]=Math.floor(n/0x20000000);
  const S=[7,12,17,22,5,9,14,20,4,11,16,23,6,10,15,21];
  const K=md5.K||(md5.K=Array.from({length:64},(_,i)=>Math.floor(Math.abs(Math.sin(i+1))*4294967296)>>>0));
  let a0=0x67452301,b0=0xefcdab89,c0=0x98badcfe,d0=0x10325476;
  for(let o=0;o<M.length;o+=16){
    let A=a0,B=b0,C=c0,D=d0;
    for(let i=0;i<64;i++){
      let F,g;
      if(i<16){F=(B&C)|(~B&D);g=i;}
      else if(i<32){F=(D&B)|(~D&C);g=(5*i+1)%16;}
      else if(i<48){F=B^C^D;g=(3*i+5)%16;}
      else{F=C^(B|~D);g=(7*i)%16;}
      F=(F+A+K[i]+M[o+g])>>>0; A=D; D=C; C=B;
      const s=S[(i>>4)*4+(i&3)];
      B=(B+((F<<s)|(F>>>(32-s))))>>>0;
    }
    a0=(a0+A)>>>0; b0=(b0+B)>>>0; c0=(c0+C)>>>0; d0=(d0+D)>>>0;
  }
  return [a0,b0,c0,d0].map(x=>{let h='';for(let j=0;j<4;j++)h+=((x>>>(8*j))&255).toString(16).padStart(2,'0');return h;}).join('');
}
if(typeof module!=='undefined') module.exports=md5;
