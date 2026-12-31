/* read-only physical memory reader, no libc. usage: mmr ADDR[,COUNT] ... */
typedef unsigned int u32;
static long sc(long n,long a,long b,long c,long d,long e,long f){
	register long v0 asm("$2")=n,a0 asm("$4")=a,a1 asm("$5")=b,a2 asm("$6")=c,a3 asm("$7")=d; 
	asm volatile("addiu $29,$29,-32\n\tsw %5,16($29)\n\tsw %6,20($29)\n\tsyscall\n\taddiu $29,$29,32":"+r"(v0),"+r"(a3):"r"(a0),"r"(a1),"r"(a2),"r"(e),"r"(f):"$1","$3","$8","$9","$10","$11","$12","$13","$14","$15","$24","$25","hi","lo","memory");
	return a3?-v0:v0;
}
static void out(const char*s,int n){sc(4004,1,(long)s,n,0,0,0);}
static void hex(u32 v,char*p){for(int i=7;i>=0;i--){p[i]="0123456789abcdef"[v&15];v>>=4;}}
static int h1(int c){return c>='0'&&c<='9'?c-'0':c>='a'&&c<='f'?c-'a'+10:-1;}
__attribute__((used)) void cmain(long*sp){
	/* snd IFINDEX COUNT HEXFRAME : raw Ethernet frame through AF_PACKET */
	int argc=sp[0];char**av=(char**)(sp+1);static unsigned char f[1600];int n=0,ifi=0,cnt=0;
	if(argc<4)sc(4001,1,0,0,0,0,0);
	for(const char*p=av[1];*p;p++)ifi=ifi*10+*p-'0';
	for(const char*p=av[2];*p;p++)cnt=cnt*10+*p-'0';
	for(const char*p=av[3];p[0]&&p[1]&&n<1514;p+=2)f[n++]=h1(p[0])<<4|h1(p[1]);
	int fd=sc(4183,17,2/*SOCK_RAW on mips is 3*/+1,0,0,0,0);if(fd<0){out("socket fail\n",12);sc(4001,2,0,0,0,0,0);}
	struct{unsigned short fam,proto;int ifi;unsigned short hat;unsigned char pt,hal,addr[8];}a={17,0,ifi,0,0,6,{0}};
	a.proto=f[12]<<8|f[13];
	int ok=0;for(int i=0;i<cnt;i++){long r=sc(4180,fd,(long)f,n,0,(long)&a,20);if(r==n)ok++;else{char b[9];hex((u32)-r,b);b[8]='\n';out("err ",4);out(b,9);break;}}
	char b[9];hex(ok,b);b[8]='\n';out("sent ",5);out(b,9);sc(4001,0,0,0,0,0,0);
}
asm(".text\n.globl __start\n.set noreorder\n__start:\n\tmove $4,$29\n\tli $1,-8\n\tand $29,$29,$1\n\taddiu $29,$29,-32\n\tj cmain\n\tnop\n");
