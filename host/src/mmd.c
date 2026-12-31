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
__attribute__((used)) void cmain(long*sp){
	/* mmd ADDR,COUNT : raw words to stdout. mmap only, never read(): the kernel panics on read() of its own text */
	int argc=sp[0];char**av=(char**)(sp+1);int fd=sc(4005,(long)"/dev/mem",0x0010,0,0,0,0);
	if(fd<0||argc<2)sc(4001,1,0,0,0,0,0);
	const char*s=av[1];u32 a=num(&s),n=1;if(*s==','){s++;n=num(&s);}
	while(n){long m=sc(4090,0,4096,1,1,fd,a&~4095u);u32 b[64];if(m<0&&m>-4096)sc(4001,2,0,0,0,0,0);
		do{u32 k=0;for(;k<64&&n;k++,n--,a+=4){b[k]=*(volatile u32*)(m+(a&4095));if((a&4095)==4092){k++;n--;a+=4;break;}}
			sc(4004,1,(long)b,k*4,0,0,0);}while(n&&(a&4095));
		sc(4091,m,4096,0,0,0,0);}
	sc(4001,0,0,0,0,0,0);
}
asm(".text\n.globl __start\n.set noreorder\n__start:\n\tmove $4,$29\n\tli $1,-8\n\tand $29,$29,$1\n\taddiu $29,$29,-32\n\tj cmain\n\tnop\n");
