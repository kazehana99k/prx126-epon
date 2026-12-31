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
static const u32 ok[]={0x162000c4,0x162000c8,0x162000cc,0x18c40000,0x18c40050};
__attribute__((used)) void cmain(long*sp){ /* mmw ADDR MASK VALUE : read-modify-write, only on the listed registers */
	int argc=sp[0];char**av=(char**)(sp+1);if(argc!=4){out("usage\n",6);sc(4001,2,0,0,0,0,0);}
	const char*s=av[1];u32 a=num(&s);s=av[2];u32 m=num(&s);s=av[3];u32 v=num(&s);int f=0;
	for(int i=0;i<5;i++)if(ok[i]==a)f=1;
	if(!f){out("REFUSED addr\n",13);sc(4001,3,0,0,0,0,0);}
	int fd=sc(4005,(long)"/dev/mem",0x0012 /*O_RDWR|O_SYNC*/,0,0,0,0);long p=sc(4090,0,4096,3,1,fd,a&~4095u);
	if(fd<0||(p<0&&p>-4096)){out("open/mmap fail\n",15);sc(4001,1,0,0,0,0,0);}
	volatile u32*r=(volatile u32*)(p+(a&4095));char b[30];u32 o=*r;hex(a,b);b[8]=' ';hex(o,b+9);b[17]='>';*r=(o&~m)|(v&m);hex(*r,b+18);b[26]='\n';out(b,27);
	sc(4001,0,0,0,0,0,0);
}
asm(".text\n.globl __start\n.set noreorder\n__start:\n\tmove $4,$29\n\tli $1,-8\n\tand $29,$29,$1\n\taddiu $29,$29,-32\n\tj cmain\n\tnop\n");
