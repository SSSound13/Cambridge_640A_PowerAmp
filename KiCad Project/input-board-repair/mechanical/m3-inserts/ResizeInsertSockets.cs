using System;
using System.IO;
using SolidWorks.Interop.sldworks;

// Update the existing native part; retain all user edits and the upper geometry.
public static class ResizeInsertSockets {
 static IModelDoc2 d;
 static void Dim(string feature,string name,double mm) {
  if(name=="D19"){
   var f=(IFeature)((IPartDoc)d).FeatureByName(feature);
   var def=(IExtrudeFeatureData2)f.GetDefinition();
   if(!def.AccessSelections(d,null))throw new Exception("Feature access failed "+feature);
   def.FromOffsetDistance=Math.Abs(mm)/1000;
   def.FromOffsetReverse=mm<0;
   if(!f.ModifyDefinition(def,d,null))throw new Exception("Offset change failed "+feature);
   return;
  }
  var p=(IDimension)d.Parameter(name+"@"+feature);
  if(p==null)throw new Exception("Missing dimension "+name+"@"+feature);
  p.SystemValue=mm/1000;
 }
 public static string Run(string expected,string output,string backup){
  var sw=(ISldWorks)Activator.CreateInstance(Type.GetTypeFromProgID("SldWorks.Application"));
  d=(IModelDoc2)sw.ActiveDoc;
  if(d==null || !string.Equals(d.GetPathName(),expected,StringComparison.OrdinalIgnoreCase))throw new Exception("Wrong active part");
  int e=0,w=0;
  if(!d.Extension.SaveAs(backup,0,3,null,ref e,ref w))throw new Exception("Backup failed "+e);
  IFeature socket=null,sketch=null;
  for(var f=(IFeature)d.FirstFeature();f!=null;f=(IFeature)f.GetNextFeature()){
   if(f.Name.StartsWith("Heat_insert_sockets_")){socket=f;break;}
   if(f.GetTypeName2()=="ProfileFeature")sketch=f;
  }
  if(socket==null||sketch==null)throw new Exception("Socket feature missing");
  var sk=(ISketch)sketch.GetSpecificFeature2();
  var segs=(object[])sk.GetSketchSegments();
  if(segs.Length!=3)throw new Exception("Expected three socket circles");
  d.ClearSelection2(true);sketch.Select2(false,0);d.EditSketch();
  foreach(var segment in segs)((ISketchArc)segment).SetRadius(.0023);
  d.SketchManager.InsertSketch(true);d.ClearSelection2(true);
  for(int i=1;i<=3;i++){
   Dim("Lower_M3_boss_H"+i+"_OD9p5","D1",9.5);
   Dim("Lower_M3_boss_H"+i+"_OD9p5","D19",-11);
  }
  for(int i=1;i<=2;i++){
   Dim("Outside_edge_bridge_H"+i,"D1",14.25);
   Dim("Outside_edge_bridge_H"+i,"D19",-9);
   Dim("Lower_front_arm_H"+i,"D19",-9);
  }
  Dim("Lower_S4_rib_junction","D19",-9);
  Dim("Lower_connecting_ribs","D19",-9);
  Dim("M3_free_passages_D3p4","D1",19.2);
  Dim(socket.Name,"D1",8.1);
  socket.Name="Heat_insert_sockets_D4p6_L8";
  d.ForceRebuild3(false);
  var bodies=(object[])((IPartDoc)d).GetBodies2(0,false);
  if(bodies==null||bodies.Length!=1)throw new Exception("Not one solid");
  foreach(var segment in (object[])sk.GetSketchSegments())
   if(Math.Abs(((ISketchArc)segment).GetRadius()-.0023)>1e-8)throw new Exception("Radius not changed");
  if(!d.Save3(1,ref e,ref w))throw new Exception("Native save failed "+e);
  if(!d.Extension.SaveAs(Path.Combine(output,"SupportFrame_M3_DRAFT.SLDPRT"),0,3,null,ref e,ref w))throw new Exception("Native copy failed "+e);
  if(!d.Extension.SaveAs(Path.Combine(output,"SupportFrame_M3_DRAFT.step"),0,1,null,ref e,ref w))throw new Exception("STEP failed "+e);
  d.ShowNamedView2("",7);d.ViewZoomtofit2();d.GraphicsRedraw2();
  d.SaveBMP(Path.Combine(output,"SupportFrame_M3_DRAFT.bmp"),1400,1000);
  return "Three sockets diameter 4.6 mm, depth 8 mm; one connected solid. Lower boss height 9.5 mm.";
 }
}
