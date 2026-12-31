/* bulk PON core register reader over the pon_mbox netlink family. usage: rr [-a] START,COUNT ...  (-a prints zeros too) */
typedef unsigned int u32;
static long sc(long n,long a,long b,long c,long d,long e,long f){
	register long v0 asm("$2")=n,a0 asm("$4")=a,a1 asm("$5")=b,a2 asm("$6")=c,a3 asm("$7")=d; 
	asm volatile("addiu $29,$29,-32\n\tsw %5,16($29)\n\tsw %6,20($29)\n\tsyscall\n\taddiu $29,$29,32":"+r"(v0),"+r"(a3):"r"(a0),"r"(a1),"r"(a2),"r"(e),"r"(f):"$1","$3","$8","$9","$10","$11","$12","$13","$14","$15","$24","$25","hi","lo","memory");
	return a3?-v0:v0;
}
static void out(const char*s,int n){sc(4004,1,(long)s,n,0,0,0);}
static void hex(u32 v,char*p){for(int i=7;i>=0;i--){p[i]="0123456789abcdef"[v&15];v>>=4;}}
static u32 num(const char**s){u32 v=0;const char*p=*s;int b=10;if(p[0]=='0'&&(p[1]=='x')){p+=2;b=16;}
	for(;;p++){int c=*p,d;if(c>='0'&&c<='9')d=c-'0';else if(b==16&&c>='a'&&c<='f')d=c-'a'+10;else break;v=v*b+d;}*s=p;return v;}

typedef unsigned short u16; typedef unsigned char u8;
static u8 B[8192]; static int n;
static void p32(u32 v){*(u32*)(B+n)=v;n+=4;} static void p16(u16 v){*(u16*)(B+n)=v;n+=2;}
static void attr(int t,const void*d,int l){p16(4+l);p16(t);for(int i=0;i<l;i++)B[n++]=((const u8*)d)[i];while(n&3)B[n++]=0;}
static void beg(int type,int cmd,int ver){n=0;p32(0);p16(type);p16(1);p32(7);p32(0);B[n++]=cmd;B[n++]=ver;B[n++]=0;B[n++]=0;}
static int talk(int fd){*(u32*)B=n;sc(4004,fd,(long)B,n,0,0,0);n=sc(4003,fd,(long)B,sizeof B,0,0,0);return n;}
static u8*find(int t,int*l){for(int o=20;o+4<=n;){int L=*(u16*)(B+o),T=*(u16*)(B+o+2)&0x3fff;if(L<4)break;if(T==t){*l=L-4;return B+o+4;}o+=(L+3)&~3;}return 0;}
static void fail(const char*m,u32 v){char b[10];out(m,6);hex(v,b);b[8]='\n';out(b,9);sc(4001,1,0,0,0,0,0);}
__attribute__((used)) void cmain(long*sp){
	int argc=sp[0],l,all=0;char**av=(char**)(sp+1);int fd=sc(4183,16,3,16,0,0,0);if(fd<0)fail("socket",fd);
	beg(16,3,1);attr(2,"pon_mbox",9);if(talk(fd)<0)fail("ctrl  ",n);u8*p=find(1,&l);if(!p)fail("family",n);int fam=*(u16*)p;
	for(int i=1;i<argc;i++){const char*s=av[i];if(*s=='-'){all=1;continue;}
		u32 a=num(&s),c=1;if(*s==','){s++;c=num(&s);}
		while(c){u32 k=c>100?100:c,q[2]={k,a};u8 rw=1,ack=0;u16 cmd=0xe1;
			beg(fam,1,1);attr(1,&rw,1);attr(2,&cmd,2);attr(3,&ack,1);attr(4,q,8);
			if(talk(fd)<0)fail("send  ",n);if(*(u16*)(B+4)==2)fail("nlerr ",*(u32*)(B+16));
			p=find(4,&l);if(!p||l<8+4*(int)k)fail("short ",p?l:0xffffffff);
			for(u32 j=0;j<k;j++){u32 v=((u32*)(p+8))[j];char b[20];if(!v&&!all)continue;hex(a+j,b);b[8]='=';hex(v,b+9);b[17]='\n';out(b,18);}
			a+=k;c-=k;}
	}
	sc(4001,0,0,0,0,0,0);
}
asm(".text\n.globl __start\n.set noreorder\n__start:\n\tmove $4,$29\n\tli $1,-8\n\tand $29,$29,$1\n\taddiu $29,$29,-32\n\tj cmain\n\tnop\n");
