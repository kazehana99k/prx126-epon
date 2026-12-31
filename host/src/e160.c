/* read-only physical memory reader, no libc. usage: mmr ADDR[,COUNT] ... */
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
static int core; /* 0x18440000: only 0 (pause switch core) and 0x8000 (run) */
static int ok(u32 a){if(a==0x18440000u)return core; /* switch-side MACsec only: enable word and the two EIP-160 blocks */
	return !(a&3)&&(a==0x18440008u||(a>=0x18700000u&&a<0x18710000u)||(a>=0x18720000u&&a<0x18730000u));}
__attribute__((used)) void cmain(long*sp){
	/* e160 ADDR=VAL | ADDR | ADDR,COUNT ... : write / read, refuses every other address */
	int argc=sp[0];char**av=(char**)(sp+1);int fd=sc(4005,(long)"/dev/mem",0x0012,0,0,0,0);
	if(fd<0){out("open fail\n",10);sc(4001,1,0,0,0,0,0);}
	for(int i=1;i<argc;i++){const char*s=av[i];u32 a=num(&s),n=1,v=0,w=0;
		if(*s=='='){s++;v=num(&s);w=1;}else if(*s==','){s++;n=num(&s);}
		core=!w||v==0||v==0x8000;
		for(;n;n--,a+=4){char b[20];if(!ok(a)){out("refused\n",8);sc(4001,3,0,0,0,0,0);}
			long m=sc(4090,0,4096,w?3:1,1,fd,a&~4095u);if(m<0&&m>-4096){out("mmap fail\n",10);sc(4001,2,0,0,0,0,0);}
			volatile u32*p=(volatile u32*)(m+(a&4095));if(w){*p=v;asm volatile("sync");}else{u32 r=*p;hex(a,b);b[8]='=';hex(r,b+9);b[17]='\n';out(b,18);}
			sc(4091,m,4096,0,0,0,0);}
	}
	sc(4001,0,0,0,0,0,0);
}
asm(".text\n.globl __start\n.set noreorder\n__start:\n\tmove $4,$29\n\tli $1,-8\n\tand $29,$29,$1\n\taddiu $29,$29,-32\n\tj cmain\n\tnop\n");
