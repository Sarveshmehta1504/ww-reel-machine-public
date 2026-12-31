#import <Metal/Metal.h>
#import <Foundation/Foundation.h>
#include <vector>
#include <fstream>
#include <cmath>
#include <cstdio>
#include <algorithm>
using namespace std;
struct Pose{float F,D,s,t,data[272];};
struct Scene{Pose A,B;float size[4];};
struct Part{id<MTLBuffer> v,f;int g,count;float at;};
int main(int argc,char** argv){@autoreleasepool{
 int W=atoi(argv[1]),H=W*16/9;
 id<MTLDevice> dev=MTLCreateSystemDefaultDevice();
 auto queue=[dev newCommandQueue];NSError* e=nil;
 auto lib=[dev newLibraryWithSource:[NSString stringWithContentsOfFile:@"race.metal" encoding:NSUTF8StringEncoding error:&e] options:nil error:&e];
 if(!lib){NSLog(@"%@",e);return 1;}
 auto rp=[MTLRenderPipelineDescriptor new];rp.vertexFunction=[lib newFunctionWithName:@"model"];rp.fragmentFunction=[lib newFunctionWithName:@"paint"];
 auto hdr=MTLPixelFormatRGBA16Float;
 rp.colorAttachments[0].pixelFormat=rp.colorAttachments[1].pixelFormat=hdr;rp.depthAttachmentPixelFormat=MTLPixelFormatDepth32Float;
 auto pipe=[dev newRenderPipelineStateWithDescriptor:rp error:&e];if(!pipe){NSLog(@"%@",e);return 2;}
 auto desc=[MTLDepthStencilDescriptor new];desc.depthWriteEnabled=YES;desc.depthCompareFunction=MTLCompareFunctionLess;
 auto depth=[dev newDepthStencilStateWithDescriptor:desc];
 auto tex=[&](int w,int h,MTLPixelFormat pf,bool mips=false,bool rw=false){
 auto d=[MTLTextureDescriptor texture2DDescriptorWithPixelFormat:pf width:w height:h mipmapped:mips];
 d.usage=rw?(MTLTextureUsageShaderRead|MTLTextureUsageShaderWrite):(MTLTextureUsageRenderTarget|MTLTextureUsageShaderRead);d.storageMode=MTLStorageModeShared;
 return [dev newTextureWithDescriptor:d];};
 auto dep=tex(W,H,MTLPixelFormatDepth32Float);auto color=tex(W,H,hdr);auto fx=tex(W,H,hdr);auto mirror=tex(W,H,hdr);
 auto glow=tex(W/4,H/4,hdr,true,true);auto out=tex(W,H,MTLPixelFormatRGBA8Unorm,false,true);
 auto atlas=tex(2048,2048,MTLPixelFormatRGBA8Unorm,true,true);
 NSData* data=[NSData dataWithContentsOfFile:@"cache/atlas.bin"];
 [atlas replaceRegion:MTLRegionMake2D(0,0,2048,2048) mipmapLevel:0 withBytes:data.bytes bytesPerRow:8192];
 auto c0=[queue commandBuffer];auto blt=[c0 blitCommandEncoder];[blt generateMipmapsForTexture:atlas];[blt endEncoding];[c0 commit];
 auto bloom=[dev newComputePipelineStateWithFunction:[lib newFunctionWithName:@"bloom"] error:&e];
 auto finish=[dev newComputePipelineStateWithFunction:[lib newFunctionWithName:@"finish"] error:&e];
 if(!finish||!bloom){NSLog(@"%@",e);return 2;}
 vector<Part> parts;ifstream list("cache/list");int g,n,m;float at;
 while(list>>g>>at>>n>>m){
   char file[80];snprintf(file,sizeof(file),"cache/%03d.bin",(int)parts.size());
   ifstream input(file,ios::binary);
   auto vb=[dev newBufferWithLength:n*48 options:MTLResourceStorageModeShared];
   auto ib=[dev newBufferWithLength:m*12 options:MTLResourceStorageModeShared];
   input.read((char*)vb.contents,n*48);input.read((char*)ib.contents,m*12);if(!input)return 3;
   parts.push_back({vb,ib,g,m*3,at});
 }
 vector<Pose> anim(1152);ifstream bin("cache/poses.bin",ios::binary);bin.read((char*)anim.data(),sizeof(Pose)*1152);if(!bin)return 4;
 ifstream shots("cache/shots");vector<int> cuts;int x;while(shots>>x)cuts.push_back(x);
 vector<unsigned char> pix(W*H*4);
 for(int arg=2;arg<argc;arg++){@autoreleasepool{
 int f=atoi(argv[arg]);Scene s{anim[f],anim[find(cuts.begin(),cuts.end(),f)!=cuts.end()?f:f-1],{(float)W,(float)H,0,0}};
 auto cmd=[queue commandBuffer];
 for(int pass=1;pass>=0;pass--){
 auto rd=[MTLRenderPassDescriptor renderPassDescriptor];rd.depthAttachment.texture=dep;rd.depthAttachment.loadAction=MTLLoadActionClear;rd.depthAttachment.clearDepth=1.;
 for(int z=0;z<2;z++){
 auto a=rd.colorAttachments[z];a.texture=z?fx:(pass?mirror:color);
 a.loadAction=MTLLoadActionClear;a.storeAction=MTLStoreActionStore;a.clearColor=pass?MTLClearColorMake(.072,.135,.23,0):MTLClearColorMake(0,0,0,0);
 }
 auto enc=[cmd renderCommandEncoderWithDescriptor:rd];[enc setRenderPipelineState:pipe];[enc setDepthStencilState:depth];
 [enc setVertexBytes:&s length:sizeof(s) atIndex:1];[enc setFragmentBytes:&s length:sizeof(s) atIndex:1];
 [enc setFragmentTexture:atlas atIndex:0];[enc setFragmentTexture:pass?atlas:mirror atIndex:1];
 for(auto &o:parts){
  if(o.at!=-1 && fabsf(o.at-s.A.s)>235)continue;
  int call[2]={o.g,pass};
  [enc setVertexBytes:call length:8 atIndex:2];[enc setFragmentBytes:call length:8 atIndex:2];
  [enc setVertexBuffer:o.v offset:0 atIndex:0];
  [enc drawIndexedPrimitives:MTLPrimitiveTypeTriangle indexCount:o.count indexType:MTLIndexTypeUInt32 indexBuffer:o.f indexBufferOffset:0];
 }
 [enc endEncoding];
 }
 auto b=[cmd computeCommandEncoder];[b setComputePipelineState:bloom];[b setTexture:color atIndex:0];[b setTexture:glow atIndex:1];
 [b dispatchThreads:MTLSizeMake(W/4,H/4,1) threadsPerThreadgroup:MTLSizeMake(8,8,1)];[b endEncoding];
 auto bl=[cmd blitCommandEncoder];[bl generateMipmapsForTexture:glow];[bl endEncoding];
 auto fin=[cmd computeCommandEncoder];[fin setComputePipelineState:finish];
 [fin setTexture:color atIndex:0];[fin setTexture:fx atIndex:1];[fin setTexture:glow atIndex:2];[fin setTexture:out atIndex:3];[fin setBytes:&s length:sizeof(s) atIndex:0];
 [fin dispatchThreads:MTLSizeMake(W,H,1) threadsPerThreadgroup:MTLSizeMake(8,8,1)];[fin endEncoding];
 [cmd commit];[cmd waitUntilCompleted];if(cmd.error){NSLog(@"%@",cmd.error);return 5;}
 [out getBytes:pix.data() bytesPerRow:W*4 fromRegion:MTLRegionMake2D(0,0,W,H) mipmapLevel:0];fwrite(pix.data(),1,pix.size(),stdout);
 }}
 return 0;
}}
