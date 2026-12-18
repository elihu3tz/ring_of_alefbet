#include <stdio.h>
#include <string.h>
extern unsigned char classify(const char*, unsigned long);
extern unsigned char route(const char*, unsigned long, unsigned int);
int main(int c, char**v){
 const char* L[]={"stack.bundle: roots { 0407364 09ca6a3 }","main.bundle: roots { 90a9bc2 }","main-node.bundle: roots { 90a9bc2 }","run-node-logs.bundle: roots { 90a9bc2 }","els-r-plumbing.bundle: roots { 231b3f0 }","Shell cwd was reset to /home/user",
 "Shell cwd was reset to ","Shell cwd was reset to /a\nb","Shell cwd was reset to /a\r"," Shell cwd was reset to /a", c>1?v[1]:"(none)"};
 for(int i=0;i<11;i++) printf("%d|classify=%u|route0=%u|route1=%u|%s\n",i,classify(L[i],strlen(L[i])),route(L[i],strlen(L[i]),0),route(L[i],strlen(L[i]),1),L[i]);
 return 0;}
