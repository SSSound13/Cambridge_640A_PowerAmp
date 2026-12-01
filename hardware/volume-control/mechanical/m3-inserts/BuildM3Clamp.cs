using System;
using System.IO;
using System.Collections.Generic;
using SolidWorks.Interop.sldworks;

// Millimetres at the public interface; SolidWorks API uses metres.
// Continue from the user's open upper frame, preserving it as an unmodified file.
public static class BuildM3Clamp {
 static ISldWorks sw; static IModelDoc2 d; static string root;
 static List<string> log=new List<string>();
 static double M(double v){return v/1000;}
 static void Check(bool ok,string message){if(!ok)throw new Exception(message);}
 static void Save(string name,int opts=1){int e=0,w=0;Check(d.Extension.SaveAs(Path.Combine(root,name),0,opts,null,ref e,ref w),"Save "+name+" error "+e);log.Add("Saved "+name+" warnings "+w);}
 static void Sketch(){
  d.ClearSelection2(true);IFeature p=(IFeature)d.FirstFeature();
  while(p!=null && p.GetTypeName2()!="RefPlane")p=(IFeature)p.GetNextFeature();
  Check(p!=null && p.Select2(false,0),"Front plane missing");
  d.SketchManager.InsertSketch(true);d.SketchManager.AddToDB=true;
 }
 static void End(){d.SketchManager.AddToDB=false;d.SketchManager.InsertSketch(true);}
 static void Circle(double x,double y,double r){Check(d.SketchManager.CreateCircleByRadius(M(x),M(y),0,M(r))!=null,"Circle failed");}
 static void Rect(double x1,double y1,double x2,double y2){
  double[,] v={{x1,y1},{x2,y1},{x2,y2},{x1,y2}};
  for(int i=0;i<4;i++)d.SketchManager.CreateLine(M(v[i,0]),M(v[i,1]),0,M(v[(i+1)%4,0]),M(v[(i+1)%4,1]),0);
 }
 static void Boss(string name,double z,double height){
  End();var f=d.FeatureManager.FeatureExtrusion3(true,false,false,0,0,M(height),0,false,false,false,false,0,0,false,false,false,false,true,true,true,3,M(z),false);
  Check(f!=null,"Boss failed "+name);f.Name=name;d.ClearSelection2(true);d.ForceRebuild3(false);log.Add(name);
 }
 static void Cut(string name,double start,double depth){
  End(); // Default cut direction is -Z; start above the volume to remove.
  var f=d.FeatureManager.FeatureCut3(true,false,false,0,0,M(depth),0,false,false,false,false,0,0,false,false,false,false,false,true,true,false,false,false,3,M(start),false);
  Check(f!=null,"Cut failed "+name);f.Name=name;d.ClearSelection2(true);d.ForceRebuild3(false);log.Add(name);
 }
 public static string Run(string output,string sourceExpected,double boardThickness,double insertLength,double socketDiameter){
  root=output;Directory.CreateDirectory(root);
  sw=(ISldWorks)Activator.CreateInstance(Type.GetTypeFromProgID("SldWorks.Application"));
  d=(IModelDoc2)sw.ActiveDoc;Check(d!=null,"No active part");
  Check(string.Equals(d.GetPathName(),sourceExpected,StringComparison.OrdinalIgnoreCase),"Active document changed: "+d.GetPathName());
  Check(!d.GetSaveFlag(),"Source contains unsaved changes; save separately first");
  Save("UpperFrame_Source.SLDPRT",3); // silent + copy; original remains untouched
  Save("SupportFrame_M3_DRAFT.SLDPRT",3);
  int err=0,warn=0;
  d=(IModelDoc2)sw.OpenDoc6(Path.Combine(root,"SupportFrame_M3_DRAFT.SLDPRT"),1,1,"",ref err,ref warn);
  Check(d!=null,"Cannot open copied part "+err);
  sw.ActivateDoc3(d.GetTitle(),false,0,ref err);
  bool pref=sw.GetUserPreferenceToggle(10);sw.SetUserPreferenceToggle(10,false);
  try {
   double bottom=-boardThickness-insertLength-1.5;
   double lowRib=bottom+2.0;
   double[,] centers={{7.5,40.176108},{3.75,3.876108},{42,40.176108}};
   // Front bridges outside assumed factory-board front edge X=0.
   // The two arms intersect existing upper posts; the back remains open for insertion.
   for(int i=0;i<2;i++){
    double x=centers[i,0],y=centers[i,1];
    Sketch();Rect(-3.6,y-2,x,y+2);Boss("Upper_front_arm_H"+(i+1),3.25,2);
    Sketch();Rect(-3.6,y-2,-.6,y+2);Boss("Outside_edge_bridge_H"+(i+1),lowRib,5.25-lowRib);
    Sketch();Rect(-3.6,y-2,x,y+2);Boss("Lower_front_arm_H"+(i+1),lowRib,2);
   }
   for(int i=0;i<3;i++){
    Sketch();Circle(centers[i,0],centers[i,1],4.75);
    Boss("Lower_M3_boss_H"+(i+1)+"_OD9p5",bottom,insertLength+1.5);
   }
   // Join the two lower rib ends at S4 without adding a fourth fastener.
   Sketch();Circle(22.5,10.176108,3);Boss("Lower_S4_rib_junction",lowRib,2);
   // Reuse the proven planar rib routes, below the board soldering plane.
   Sketch();var points=new List<double[]>();
   Action flush=()=>{for(int i=0;i<points.Count;i++){var a=points[i];var b=points[(i+1)%points.Count];d.SketchManager.CreateLine(M(a[0]),M(a[1]),0,M(b[0]),M(b[1]),0);}points.Clear();};
   foreach(var line in File.ReadAllLines(Path.Combine(root,"..","frame-ribs.csv"))){if(line=="NEW"){flush();continue;}var a=line.Split(',');points.Add(new double[]{double.Parse(a[0],System.Globalization.CultureInfo.InvariantCulture),double.Parse(a[1],System.Globalization.CultureInfo.InvariantCulture)});}flush();
   Boss("Lower_connecting_ribs",lowRib,2);
   Sketch();for(int i=0;i<3;i++)Circle(centers[i,0],centers[i,1],1.7);
   Cut("M3_free_passages_D3p4",8.1,8.2-bottom);
   Sketch();for(int i=0;i<3;i++)Circle(centers[i,0],centers[i,1],socketDiameter/2);
   Cut("Heat_insert_sockets_DRAFT_D"+socketDiameter+"_L"+insertLength,bottom+insertLength,insertLength+.1);
   var bodies=(object[])((IPartDoc)d).GetBodies2(0,false);Check(bodies!=null && bodies.Length==1,"Expected one connected solid");
   log.Add("One connected solid; board="+boardThickness+"; repair stack=.57; insert OD provisional=5.5; socket D="+socketDiameter+"; insert L="+insertLength);
   d.MaterialPropertyValues=new double[]{.92,.60,.16,.3,.7,.25,.3,0,0};
   d.ShowNamedView2("",7);d.ViewZoomtofit2();d.GraphicsRedraw2();
   Save("SupportFrame_M3_DRAFT.SLDPRT");Save("SupportFrame_M3_DRAFT.step");
   Check(d.SaveBMP(Path.Combine(root,"SupportFrame_M3_DRAFT.bmp"),1400,1000),"Preview failed");
   File.WriteAllLines(Path.Combine(root,"build.log"),log);return string.Join("\n",log);
  } catch(Exception ex){log.Add(ex.ToString());File.WriteAllLines(Path.Combine(root,"build.log"),log);throw;}
  finally{sw.SetUserPreferenceToggle(10,pref);}
 }
}
