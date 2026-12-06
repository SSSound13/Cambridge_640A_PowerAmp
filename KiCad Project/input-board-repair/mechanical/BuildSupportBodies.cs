using System;
using System.IO;
using System.Collections.Generic;
using SolidWorks.Interop.sldworks;
using SolidWorks.Interop.swconst;

// API dimensions in metres. Four editable posts joined by a suppressible rib feature.
public static class BuildSupportBodies {
 static ISldWorks sw; static IModelDoc2 doc; static string root;
 static List<string> log=new List<string>();
 static double mm(double x) {return x/1000.0;}
 static void Check(bool b,string msg) {if(!b)throw new Exception(msg);}
 static void Save(string file) {
  int e=0,w=0;
  Check(doc.Extension.SaveAs(Path.Combine(root,file),0,1,null,ref e,ref w),"Save failed "+file+" errors="+e);
  log.Add("saved "+file+" warnings="+w);
 }
 static void Post(string name,double x,double y,double z,double h,bool drilled) {
  doc.ClearSelection2(true);
  IFeature plane=(IFeature)doc.FirstFeature();
  while(plane!=null && plane.GetTypeName2()!="RefPlane")plane=(IFeature)plane.GetNextFeature();
  Check(plane!=null && plane.Select2(false,0),"Cannot select front plane");
  doc.SketchManager.InsertSketch(true);doc.SketchManager.AddToDB=true;
  var outer=doc.SketchManager.CreateCircleByRadius(mm(x),mm(y),0,mm(3));
  SketchSegment inner=null;
  if(drilled)inner=doc.SketchManager.CreateCircleByRadius(mm(x),mm(y),0,mm(1.1));
  Check(outer!=null && (!drilled || inner!=null),"Circle creation failed");
  doc.SketchManager.AddToDB=false;
  // Circle radii are set directly by API; avoids modal dimension-entry dialogs.
  doc.ClearSelection2(true);doc.SketchManager.InsertSketch(true);
  var boss=doc.FeatureManager.FeatureExtrusion3(true,false,false,0,0,mm(h),0,false,false,false,false,0,0,false,false,false,false,false,true,true,3,mm(z),false);
  Check(boss!=null,"Extrude failed "+name);boss.Name=name;
  doc.ClearSelection2(true);doc.ForceRebuild3(false);
  log.Add(name+" centre_mm="+x+","+y+" bottom_z_mm="+z+" height_mm="+h+" pilot_mm="+(drilled?2.2:0));
  File.WriteAllLines(Path.Combine(root,"solidworks-build.log"),log);
 }
 static void Ribs() {
  doc.ClearSelection2(true);IFeature plane=(IFeature)doc.FirstFeature();
  while(plane!=null && plane.GetTypeName2()!="RefPlane")plane=(IFeature)plane.GetNextFeature();
  Check(plane.Select2(false,0),"Rib plane selection failed");doc.SketchManager.InsertSketch(true);doc.SketchManager.AddToDB=true;
  var points=new List<double[]>();
  Action flush=()=>{for(int i=0;i<points.Count;i++){var a=points[i];var b=points[(i+1)%points.Count];doc.SketchManager.CreateLine(mm(a[0]),mm(a[1]),0,mm(b[0]),mm(b[1]),0);}points.Clear();};
  foreach(string line in File.ReadAllLines(Path.Combine(root,"frame-ribs.csv"))){
   if(line=="NEW"){flush();continue;}
   var a=line.Split(',');points.Add(new double[]{double.Parse(a[0],System.Globalization.CultureInfo.InvariantCulture),double.Parse(a[1],System.Globalization.CultureInfo.InvariantCulture)});
  }flush();doc.SketchManager.AddToDB=false;doc.SketchManager.InsertSketch(true);
  var f=doc.FeatureManager.FeatureExtrusion3(true,false,false,0,0,mm(2),0,false,false,false,false,0,0,false,false,false,false,true,true,true,3,mm(3.25),false);
  Check(f!=null,"Rib extrusion failed");f.Name="Connecting_ribs_Z3p25_to_5p25";doc.ClearSelection2(true);doc.ForceRebuild3(false);
  var bds=(object[])((IPartDoc)doc).GetBodies2(0,false);Check(bds.Length==1,"Ribs did not merge all four posts");
  log.Add("FINAL: one connected solid; suppress Connecting_ribs feature for four separate posts");
 }
 public static string Run(string directory) {
  root=directory;Directory.CreateDirectory(root);
  sw=(ISldWorks)Activator.CreateInstance(Type.GetTypeFromProgID("SldWorks.Application"));sw.Visible=true;
  bool oldDim=sw.GetUserPreferenceToggle(10);sw.SetUserPreferenceToggle(10,false);
  try {
   doc=(IModelDoc2)sw.NewDocument(@"C:\ProgramData\SOLIDWORKS\SOLIDWORKS 2025\templates\gost-part.prtdot",0,0,0);
   Check(doc!=null,"New part failed");
   Post("H1_height_7p43_base_0p57",7.5,40.176108,.57,7.43,true);
   Post("H2_height_7p43_base_0p57",3.75,3.876108,.57,7.43,true);
   Post("H3_height_8p00_base_0p00",42,40.176108,0,8,true);
   Post("S4_plain_support_7p43",22.5,10.176108,.57,7.43,false);
   var bodies=(object[])((IPartDoc)doc).GetBodies2(0,false);
   Check(bodies!=null && bodies.Length==4,"Expected four separate solid bodies");
   foreach(IBody2 body in bodies) {
    var box=(double[])body.GetBodyBox();log.Add("BODY "+body.Name+" bbox_m="+string.Join(",",box));
    Check(Math.Abs(box[5]-.008)<1e-5,"Body tops are not coplanar at 8 mm");
    double h=box[5]-box[2];Check(Math.Abs(h-.00743)<1e-5 || Math.Abs(h-.008)<1e-5,"Unexpected body height");
   }
   Ribs();
   doc.MaterialPropertyValues=new double[]{.92,.60,.16,.3,.7,.25,.3,0,0};
   doc.ShowNamedView2("",7);doc.ViewZoomtofit2();doc.GraphicsRedraw2();
   Save("SupportFrame.SLDPRT");Save("SupportFrame.step");
   int oldStl=sw.GetUserPreferenceIntegerValue(211);bool oldInfo=sw.GetUserPreferenceToggle(70),oldPreview=sw.GetUserPreferenceToggle(191);
   try{sw.SetUserPreferenceIntegerValue(211,0);sw.SetUserPreferenceToggle(70,false);sw.SetUserPreferenceToggle(191,false);Save("SupportFrame.stl");}
   finally{sw.SetUserPreferenceIntegerValue(211,oldStl);sw.SetUserPreferenceToggle(70,oldInfo);sw.SetUserPreferenceToggle(191,oldPreview);}
   Check(doc.SaveBMP(Path.Combine(root,"SupportFrame.bmp"),1400,1000),"Preview export failed");
   File.WriteAllLines(Path.Combine(root,"solidworks-build.log"),log);return "SUCCESS\n"+string.Join("\n",log);
  }catch(Exception ex){log.Add(ex.ToString());File.WriteAllLines(Path.Combine(root,"solidworks-build.log"),log);throw;}
  finally{sw.SetUserPreferenceToggle(10,oldDim);}
 }
}
