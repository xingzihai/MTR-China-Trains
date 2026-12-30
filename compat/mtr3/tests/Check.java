// SPDX-License-Identifier: AGPL-3.0-only
// Real MTR TrainType, NTE OBJ decoder, Matrices and Rhino. Stub the GPU and route.
import vendor.cn.zbx1425.mtrsteamloco.org.mozilla.javascript.*;
import vendor.cn.zbx1425.sowcerext.de.javagl.obj.*;
import fabric.cn.zbx1425.sowcerext.model.*;
import fabric.cn.zbx1425.sowcerext.model.loader.ObjModelLoader;
import fabric.cn.zbx1425.sowcer.math.Matrices;
import net.minecraft.class_2960;
import java.io.*;
import java.util.*;
import java.util.zip.*;
import java.awt.image.BufferedImage;
import java.nio.file.*;
import java.lang.reflect.Method;
import com.google.gson.*;
public class Check {
 static ZipFile z;
 static int uploads,calls,closed,frames;
 static long faces;
 static final Set<String> decoded=new HashSet<>();

 public static class Res {
  public static Object manager(){return null;}
  public static class_2960 id(String text){return new class_2960(text);}
  static InputStream read(class_2960 id)throws Exception{
   String path="assets/"+id.toString().replace(':','/');
   var entry=z.getEntry(path);if(entry==null)throw new IOException(path);
   return z.getInputStream(entry);
  }
  public static String readString(class_2960 id)throws Exception{try(var s=read(id)){return new String(s.readAllBytes(),java.nio.charset.StandardCharsets.UTF_8);}}
  public static java.awt.Font getSystemFont(String name){return new java.awt.Font("Dialog",0,30);}
 }
 public static class Models {
  static RawModel model(Obj o,class_2960 id)throws Exception{
   for(Method m:ObjModelLoader.class.getDeclaredMethods()) if(m.getName().equals("loadModel")&&m.getParameterCount()==4){
    m.setAccessible(true);
    return (RawModel)m.invoke(null,o,id,null,null);
   }
   throw new Error();
  }
  public static Map<String,RawModel> loadPartedRawModel(Object mgr,class_2960 id,Object opt)throws Exception{
   if(!decoded.add(id.toString()))throw new Error("repeated OBJ "+id);
   var map=new HashMap<String,RawModel>();
   try(var s=Res.read(id)){
    Obj obj=ObjReader.read(s);
    for(var e:ObjSplitting.splitByGroups(obj).entrySet())map.put(e.getKey(),model(e.getValue(),id));
   }
   return map;
  }
  public static RawModel loadRawModel(Object mgr,class_2960 id,Object opt)throws Exception{
   try(var s=Res.read(id)){return model(ObjReader.read(s),id);}
  }
 }
 public static class Holder {
  public void uploadLater(RawModel m){
   uploads++;faces+=m.getFaceCount();if(m.getFaceCount()==0)throw new Error("empty");
   for(var mesh:m.meshList.values()) {
    if(mesh.materialProp.texture==null)throw new Error("no texture");
    mesh.validateVertIndex();
   }
  }
  public void close(){closed++;}
 }
 public static class Screen {
  public java.awt.Graphics2D graphics;
  public class_2960 identifier=Res.id("mock:test");
  public Screen(int w,int h){graphics=new BufferedImage(w,h,2).createGraphics();}
  public void upload(){frames++;}
  public void close(){graphics.dispose();}
 }
 public static class Draw {
  public void drawCarModel(Holder h, int i, Matrices m){calls++;}
 }
 static void bind(Scriptable scope,String n,Class<?> cl){scope.put(n,scope,new NativeJavaClass(scope,cl));}
 public static void main(String[]args)throws Exception{
  z=new ZipFile(args[0]);Context cx=Context.enter();
  cx.setOptimizationLevel(-1);
  cx.setLanguageVersion(Context.VERSION_ES6);Scriptable scope=new ImporterTopLevel(cx);
  bind(scope,"ModelManager",Models.class);bind(scope,"Resources",Res.class);bind(scope,"RawModel",RawModel.class);
  bind(scope,"Vector3f",fabric.cn.zbx1425.sowcer.math.Vector3f.class);
  bind(scope,"GraphicsTexture",Screen.class);bind(scope,"Matrices",Matrices.class);bind(scope,"DynamicModelHolder",Holder.class);
  scope.put("ctx",scope,Context.javaToJS(new Draw(),scope));
  String js=Res.readString(Res.id("mtr:ct3/train.js"));
  var rails=z.getEntry("assets/mtrsteamloco/rails/ct3.json");
  if(rails!=null){
   var entries=new JsonParser().parse(new String(z.getInputStream(rails).readAllBytes(),java.nio.charset.StandardCharsets.UTF_8)).getAsJsonObject();
   for(var rail:entries.entrySet()){
    var spec=rail.getValue().getAsJsonObject();
    var geom=Models.loadRawModel(null,Res.id(spec.get("model").getAsString()),null);
    var tex=Res.id(spec.get("textureId").getAsString());
    try(var ignored=Res.read(tex)){}
    geom.replaceTexture("default.png",tex);
    geom.applyUVMirror(false,true);
    for(var mesh:geom.meshList.values()){
     if(!tex.equals(mesh.materialProp.texture))throw new Error("rail: "+rail.getKey());
     mesh.validateVertIndex();
    }
    System.out.println("rail "+rail.getKey()+" "+geom.getFaceCount());
   }
  }
  cx.evaluateString(scope,js,"train.js",1,null);
  var conf=new JsonParser().parse(Res.readString(Res.id("mtr:mtr_custom_resources.json"))).getAsJsonObject().getAsJsonObject("custom_trains");
  for(var e:conf.entrySet()){
   String bt=e.getValue().getAsJsonObject().get("base_type").getAsString();
   int pitch=mtr.data.TrainType.getSpacing(bt);
   if(mtr.data.TrainType.getWidth(bt)!=2)throw new Error(bt);
   String key=e.getKey().substring(4);
   String init=e.getValue().getAsJsonObject().get("script_texts").getAsJsonArray().get(0).getAsString();
   if(args.length>1&&!Arrays.asList(args).contains(key))continue;
   System.out.println("start "+key+" pitch "+pitch);
   cx.evaluateString(scope,init+"var NN=readPlan('trains/'+ctKey).cars.length; if(readPlan('trains/'+ctKey).pitch!="+pitch+")throw 'pitch';","setup",1,null);
   decoded.clear();
   cx.evaluateString(scope,Files.readString(Path.of("test.js")),"test.js",1,null);
   decoded.clear();
   cx.evaluateString(scope,"if(NN===2)exercise(3);","infill.js",1,null);
   if(uploads!=closed)throw new Error("leak");
   System.out.println("OK "+key+" totals "+faces+" triangles "+uploads+" batches "+calls+" draws "+frames+" screens");
  }
 }
}
