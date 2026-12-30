// MTR 4.1.0-beta.2 + MC 1.21.4, offline resource verification. See check_mtr.sh.
// Uses the installed mod's own CustomResources, ObjModelLoader (Javagl), part
// transforms, collision boxes and door mapper. No graphics context is created.
import java.io.*;
import java.nio.file.*;
import java.util.*;
import java.util.concurrent.ConcurrentHashMap;
import javax.imageio.ImageIO;
import net.minecraft.class_243;
import net.minecraft.class_4587;
import org.mtr.tool.Drawing;
import org.joml.Vector3f;
import net.minecraft.class_238; // Box
import org.mtr.core.serializer.JsonReader;
import org.mtr.generated.resource.VehicleResourceSchema;
import org.mtr.generated.resource.ModelPropertiesPartSchema;
import org.mtr.libraries.com.google.gson.*;
import org.mtr.libraries.it.unimi.dsi.fastutil.objects.*;
import org.mtr.model.*;
import org.mtr.resource.*;
import org.mtr.resource.ModelPropertiesPart.RawDoorModelDetails;

class CheckMTR {
    static Path root;
    static final Set<String> textures = new HashSet<>();

    static void check(boolean ok, String message) {
        if (!ok) throw new IllegalStateException(message);
    }

    static InputStream open(String id) throws IOException {
        check(id.matches("[a-z0-9_.-]+:[a-z0-9_/.-]+") && !id.contains(".."), id);
        String path = "assets/" + id.replace(':','/');
        if (Files.isRegularFile(root.resolve(path))) return Files.newInputStream(root.resolve(path));
        var in = CheckMTR.class.getResourceAsStream("/" + path);
        if (in == null) throw new FileNotFoundException(id);
        return in;
    }

    static String read(String id) {
        try (var in = open(id)) {
            return new String(in.readAllBytes(), java.nio.charset.StandardCharsets.UTF_8);
        } catch (IOException ex) { throw new UncheckedIOException(ex); }
    }

    static void texture(String id) throws IOException {
        if (textures.add(id)) try (var in = open(id)) {
            check(ImageIO.read(in) != null, id + " is not an image");
        }
    }

    // Inspect the actual parsed data immediately before MTR uploads it to the GPU.
    @SuppressWarnings("unchecked")
    static <T> T field(Object obj, Class<?> owner, String key) throws ReflectiveOperationException {
        var f = owner.getDeclaredField(key);
        f.setAccessible(true);
        return (T) f.get(obj);
    }

    static List<StoredVertexData> vertices(NewOptimizedModelGroup group) throws Exception {
        Map<?,Map<?,List<StoredVertexData>>> data = field(group, NewOptimizedModelGroup.class,
                "storedVertexConsumersForRenderStageAndTexture");
        var vertices = new ArrayList<StoredVertexData>();
        for (var stage : data.values()) for (var entry : stage.entrySet()) {
            texture(entry.getKey().toString());
            vertices.addAll(entry.getValue());
        }
        check(!vertices.isEmpty() && vertices.size() % 3 == 0, "Empty or incomplete mesh");
        return vertices;
    }

    static void verify(VehicleResource car, JsonObject spec) throws Exception {
        var floors = new ObjectArrayList<class_238>();
        var entries = new ObjectArrayList<class_238>();
        var doors = new ObjectArrayList<RawDoorModelDetails>();
        int triangles = 0;
        check(car.getLength() > 0 && car.getBogie1Position() < car.getBogie2Position(), car.getId());
        for (var key : List.of("models", "bogie1Models", "bogie2Models")) {
            List<VehicleModel> models = field(car, VehicleResourceSchema.class, key);
            var wanted = spec.getAsJsonArray(key);
            check(!models.isEmpty() && models.size() == wanted.size(), key + " failed to load");
            for (int i=0; i<models.size(); i++) {
                var model = models.get(i);
                var m = wanted.get(i).getAsJsonObject();
                var name = m.get("modelResource").getAsString();
                texture(m.get("textureResource").getAsString());
                ModelLoaderBase loader = field(model, VehicleModel.class, "modelLoaderBase");
                ConcurrentHashMap<String,NewOptimizedModelGroup> groups =
                        field(loader, ModelLoaderBase.class, "nameToNewOptimizedModelGroup");
                var props = JsonParser.parseString(read(m.get("modelPropertiesResource").getAsString())).getAsJsonObject();
                for (var item : props.entrySet()) if (item.getKey().endsWith("Resource"))
                    texture(item.getValue().getAsString());
                if(name.endsWith(".bbmodel")) {
                    var parts=new ModelProperties(field(model,VehicleModel.class,"modelPropertiesJsonReader"));
                    var ps=new PositionDefinitions(field(model,VehicleModel.class,"positionDefinitionsJsonReader"));
                    var holder=loader.get(parts,ps);
                    Map<PartCondition,ObjectArrayList<ModelDisplayPart>> displays=field(holder,BuiltVehicleModelHolder.class,"displays");
                    var faces=displays.get(PartCondition.NORMAL);
                    boolean small=name.endsWith("/platform_sign_s.bbmodel");
                    boolean side=small || name.endsWith("/platform_sign.bbmodel");
                    boolean compact=name.endsWith("/cab_compact.bbmodel");
                    boolean destination=compact || name.endsWith("/cab_terminal.bbmodel");
                    boolean front=name.contains("_front_");
                    String mountFile=m.get("positionDefinitionsResource").getAsString();
                    var mount=JsonParser.parseString(read(mountFile)).getAsJsonObject()
                            .getAsJsonArray("positionDefinitions").get(0).getAsJsonObject();
                    boolean coloured=name.endsWith("/led.bbmodel") && props.getAsJsonArray("parts").size()==2;
                    int count=mount.getAsJsonArray("positions").size()+mount.getAsJsonArray("positionsFlipped").size();
                    check(faces.size()==count*(side || destination || coloured?2:1) && count>0 && count<=2 &&
                          (count!=2 || side || destination || coloured || faces.get(0).flipped!=faces.get(1).flipped) &&
                          holder.floors.isEmpty() && holder.doorways.isEmpty(),name);
                    var uniqueDisplays=new HashSet<String>();
                    for (var d:faces) {
                        var def=field(d, ModelDisplayPart.class, "modelPropertiesPart");
                        DisplayType kind=field(def,ModelPropertiesPartSchema.class,"displayType");
                        check(uniqueDisplays.add(kind.toString()+d.flipped),"Duplicate display "+name);
                        check(kind==(front ? DisplayType.valueOf(props.getAsJsonArray("parts").get(0)
                               .getAsJsonObject().get("displayType").getAsString()) :
                               coloured && d.width==2 ? DisplayType.ROUTE_COLOR_ROUNDED :
                               side && d.width==(small?5:6) ? DisplayType.ROUTE_NUMBER :
                               (side || (destination && kind!=DisplayType.NEXT_STATION))?DisplayType.DESTINATION:DisplayType.NEXT_STATION),name);
                        var stack=new class_4587();
                        stack.method_22904(d.x,d.y,d.z);
                        Drawing.rotateYDegrees(stack,d.flipped?180:0);
                        Drawing.rotateXDegrees(stack,180);
                        d.storedMatrixTransformations.transform(stack,class_243.field_1353);
                        stack.method_22904(0,0,-.0031250000465661287);
                        var matrix=stack.method_23760().method_23761();
                        Vector3f tl=new Vector3f(), tr=new Vector3f(), bl=new Vector3f();
                        matrix.transformPosition(0,0,0,tl);
                        matrix.transformPosition(d.width/16f,0,0,tr);
                        matrix.transformPosition(0,d.height/16f,0,bl);
                        float sign=d.flipped?-1:1;
                        if (front) {
                            CheckAll.fascia(name,read(name),mount,d,tl,tr,bl);
                        } else if (side) {
                            var pos=mount.getAsJsonArray(d.flipped?"positionsFlipped":"positions").get(0).getAsJsonObject();
                            float cx=sign*(pos.get("x").getAsFloat()/16+.003125f);
                            float cy=-pos.get("y").getAsFloat()/16;
                            float cz=-pos.get("z").getAsFloat()/16;
                            boolean route=kind==DisplayType.ROUTE_NUMBER;
                            float left=cz+sign*(small?(route?.5625f:.1875f):(route?.71875f:.28125f));
                            float right=cz+sign*(small?(route?.25f:-.5625f):(route?.34375f:-.71875f));
                            check(tl.distance(cx,cy+.09375f,left)<.0001 &&
                                  tr.distance(cx,cy+.09375f,right)<.0001 &&
                                  bl.distance(cx,cy-.09375f,left)<.0001 &&
                                  cx*sign>1.39 && cx*sign<1.511 && Math.abs(cy-2.953)<.0001,
                                  "Platform display orientation "+mountFile+" "+tl+" "+tr+" "+bl);
                        } else if (destination) {
                            var pos=mount.getAsJsonArray(d.flipped?"positionsFlipped":"positions").get(0).getAsJsonObject();
                            float cx=sign*pos.get("x").getAsFloat()/16;
                            float cy=-pos.get("y").getAsFloat()/16;
                            float cz=-pos.get("z").getAsFloat()/16+.003125f*sign;
                            if(kind==DisplayType.NEXT_STATION)cy+=compact?.078125f:.140625f;
                            float fw=compact?.1875f:.25f, fh=compact?.03125f:.0625f;
                            check(tl.distance(cx-fw*sign,cy+fh,cz)<.0001 &&
                                  tr.distance(cx+fw*sign,cy+fh,cz)<.0001 &&
                                  bl.distance(cx-fw*sign,cy-fh,cz)<.0001 &&
                                  Math.abs(cx)<.85 && cy>1.91 && cy<2.31 && cz*sign<-.7,
                                  "Cab screen orientation "+mountFile+" "+tl+" "+tr+" "+bl+" "+cx+" "+cy+" "+cz);
                        } else if (kind==DisplayType.ROUTE_COLOR_ROUNDED) {
                            check(tl.distance(.4609375f*sign,3.078125f,.065625f*sign)<.0001 &&
                                  tr.distance(.5859375f*sign,3.078125f,.065625f*sign)<.0001 &&
                                  bl.distance(.4609375f*sign,2.953125f,.065625f*sign)<.0001,
                                  "Route marker orientation "+tl+" "+tr+" "+bl);
                        } else check(tl.distance(-.4375f*sign,3.09375f,.065625f*sign)<.0001 &&
                              tr.distance(.4375f*sign,3.09375f,.065625f*sign)<.0001 &&
                              bl.distance(-.4375f*sign,2.90625f,.065625f*sign)<.0001,"Station display orientation");
                    }
                    continue;
                }
                var names = new HashSet<String>();
                for (var part : props.getAsJsonArray("parts")) {
                    var p = part.getAsJsonObject();
                    for (var ref : p.getAsJsonArray("names")) names.add(ref.getAsString());
                    if (p.has("renderStage")) RenderStage.valueOf(p.get("renderStage").getAsString());
                    if (p.has("condition")) PartCondition.valueOf(p.get("condition").getAsString());
                    if (p.has("doorAnimationType")) DoorAnimationType.valueOf(p.get("doorAnimationType").getAsString());
                    if (p.has("type")) PartType.valueOf(p.get("type").getAsString());
                }
                check(!names.isEmpty() && names.equals(groups.keySet()), name + " group mismatch " + names + " / " + groups.keySet());
                var mp = new ModelProperties(field(model, VehicleModel.class, "modelPropertiesJsonReader"));
                var positions = new PositionDefinitions(field(model, VehicleModel.class, "positionDefinitionsJsonReader"));
                var body = new Object2ObjectOpenHashMap<PartCondition,NewOptimizedModelGroup>();
                mp.iterateParts(p -> p.writeCache(groups, new ConcurrentHashMap<>(), positions, body,
                        doors, new Object2ObjectOpenHashMap<>(), floors, entries, mp.getModelYOffset()));
                check(!body.isEmpty(), name + " has no visible parts");
                CheckAll.repeated(name,m.get("textureResource").getAsString(),props,
                                  read(m.get("positionDefinitionsResource").getAsString()),groups,
                                  body,key.equals("models") && i==0 &&
                                  spec.getAsJsonArray("tags").toString().contains("type:cab_"));
                for (var g : groups.values()) {
                    var verts = vertices(g);
                    for (var v : verts) {
                        float n = v.normalX()*v.normalX()+v.normalY()*v.normalY()+v.normalZ()*v.normalZ();
                        check(Float.isFinite(v.x()+v.y()+v.z()) && n>.98f && n<1.02f
                              && v.u()>=0 && v.u()<=1 && v.v()>=0 && v.v()<=1, name + " invalid vertex");
                    }
                    triangles += verts.size()/3;
                }
            }
        }
        System.out.printf("%-20s  %.2fm  %6d source triangles incl. bogies  %d floors  %d doors%n",
                car.getId(), car.getLength(), triangles, floors.size(), doors.size());
        int requiredModels=spec.getAsJsonArray("tags").toString().contains("type:cab_")?3:2;
        if (spec.getAsJsonArray("models").toString().contains("/platform_sign"))requiredModels++;
        for(var q:spec.getAsJsonArray("models"))
            if(q.getAsJsonObject().get("modelResource").getAsString().contains("_front_"))requiredModels++;
        check(spec.getAsJsonArray("models").size()==requiredModels,car.getId());
        check(!floors.isEmpty() && doors.size()==2*entries.size() && (!entries.isEmpty() || spec.getAsJsonArray("tags").toString().contains("doors:0")), "Floor or doorway count mismatch");
        for (var f : floors) {
            double height=spec.getAsJsonArray("tags").toString().contains("kind:locomotive") ? 1.35 : 1.0;
            check(Math.abs(f.field_1325-height)<.001, "Unexpected floor elevation " + f);
            check(f.field_1321 >= -car.getLength()/2-.001 && f.field_1324 <= car.getLength()/2+.001,
                    "Floor extends beyond car " + f);
        }
        for (var box : entries) {
            check(floors.stream().anyMatch(f ->
                f.field_1323 < box.field_1320 && f.field_1320 > box.field_1323 &&
                f.field_1321 < box.field_1324 && f.field_1324 > box.field_1321 &&
                Math.abs(f.field_1325 - box.field_1325) < .01), "No floor at " + box);
        }
        {
            // Even a doorless articulated segment must connect both gangways.
            var reached = new HashSet<class_238>();
            reached.add(floors.get(0));
            boolean changed;
            do {
                changed = false;
                for (var b : floors) if (!reached.contains(b) && reached.stream().anyMatch(a ->
                    a.field_1323 <= b.field_1320+.02 && b.field_1323 <= a.field_1320+.02 &&
                    a.field_1321 <= b.field_1324+.02 && b.field_1321 <= a.field_1324+.02)) {
                    reached.add(b);
                    changed = true;
                }
            } while (changed);
            check(floors.stream().allMatch(reached::contains), car.getId() + " disconnected walkable surface");
            if (spec.get("hasGangway1").getAsBoolean())
                check(floors.stream().anyMatch(f -> f.field_1321 <= .02-car.getLength()/2), "Short floor at front gangway");
            if (spec.get("hasGangway2").getAsBoolean())
                check(floors.stream().anyMatch(f -> f.field_1324 >= car.getLength()/2-.02), "Short floor at rear gangway");
        }
        verifyDoorMapping(doors, entries, car.getLength());
    }

    static void verifyDoorMapping(ObjectArrayList<RawDoorModelDetails> doors, ObjectArrayList<class_238> entries, double length) throws Exception {
        // Keep MTR's actual bounds, avoiding only the GPU upload of the door meshes.
        var bounds = new ObjectArrayList<RawDoorModelDetails>();
        for (var d : doors) bounds.add(new RawDoorModelDetails(new Object2ObjectOpenHashMap<>(),
                d.modelPropertiesPart(), d.boxes(), d.x(), d.y(), d.z(), d.flipped()));
        var holder = new BuiltVehicleModelHolder(null, new Object2ObjectOpenHashMap<>(), bounds, null,
                new Object2ObjectOpenHashMap<>(), new ObjectArrayList<>(), entries);
        holder.mapDoors(entries);
        List<?> mapped = field(holder, BuiltVehicleModelHolder.class, "builtDoorModelDetailsList");
        var used = new HashMap<class_238,Integer>();
        for (int i=0; i<doors.size(); i++) {
            var item = mapped.get(i);
            class_238 box = field(item, item.getClass(), "box");
            check(box != null, "Unmapped doorway " + box);
            // At zero yaw, the visible mesh is rotated 180 degrees around Y.
            var mesh = new ArrayList<StoredVertexData>();
            for (var group : doors.get(i).rawModels().values()) {
                mesh.addAll(vertices(group));
                Map<?,Map<?,List<StoredVertexData>>> data = field(group, NewOptimizedModelGroup.class,
                        "storedVertexConsumersForRenderStageAndTexture");
                check(data.containsKey(RenderStage.INTERIOR_TRANSLUCENT), "Leaf has no translucent pane");
                check(data.containsKey(RenderStage.INTERIOR)||data.containsKey(RenderStage.EXTERIOR),
                    "Leaf has no opaque frame");
            }

            double x = -mesh.stream().mapToDouble(StoredVertexData::x).average().orElseThrow();
            double z = -mesh.stream().mapToDouble(StoredVertexData::z).average().orElseThrow();
            double bx = (box.field_1323 + box.field_1320)/2;
            double bz = (box.field_1321 + box.field_1324)/2;
            check(x * bx > 0 && Math.abs(z-bz)<0.6,
                    "Door centre (" + x + ", " + z + ") mapped to " + box);
            var d = doors.get(i);
            var p = d.modelPropertiesPart();
            var schema = ModelPropertiesPartSchema.class;
            DoorAnimationType type=field(p, schema, "doorAnimationType");
            double ax=field(p,schema,"doorXMultiplier"), az=field(p,schema,"doorZMultiplier");
            double dx=-type.getDoorAnimationX(ax,d.flipped(),1)/16;
            double dz=-type.getDoorAnimationZ(az,!d.flipped(),1,true)/16;
            if (type == DoorAnimationType.STANDARD) {
                check(Math.abs(dx) < 1.e-8 && Math.abs(ax) > 0, "Sliding door must stay on its guide and retain its side");
            } else {
                check(dx*x > 0 && Math.abs(dx)>.085, "Plug door must move outwards");
            }
            double half=(box.field_1324-box.field_1321)/2;
            check((z-bz)*dz>0, "Door slides toward centre of opening "+z+" / "+bz+" / "+dz);
            int bit=dz>0?1:2;
            check((used.getOrDefault(box,0)&bit)==0, "Door leaves sliding in same direction");
            used.merge(box,bit,(a,b)->a|b);
            check(Math.abs(bz)+half+Math.abs(dz)<length/2 && Math.abs(dz)>half,
                  "Door must clear the doorway and stay within the car");
        }
        for (var b:entries) check(used.getOrDefault(b,0)==3,"Doorway without two mapped leaves "+b);
    }

    static void verifyRails(CustomResources resources, JsonObject cfg) throws Exception {
        var specs = new HashMap<String,JsonObject>();
        for (var ref : cfg.getAsJsonArray("rails")) {
            var r = ref.getAsJsonObject();
            var id = r.get("id").getAsString();
            check(specs.put(id,r)==null && id.equals(RailResource.getIdWithoutDirection(id)), "Invalid rail ID "+id);
        }
        var rails = new ArrayList<RailResource>();
        resources.iterateRails(rails::add);
        check(rails.size()==specs.size() && !rails.isEmpty(), "Missing rail style");
        for (var rail : rails) {
            var id = rail.getId();
            var spec = specs.remove(id);
            check(spec!=null && rail.getRepeatInterval()==.5 && rail.getModelYOffset()==0, id);
            check(!spec.get("name").getAsString().isBlank(), "Empty rail name");
            texture(spec.get("textureResource").getAsString());
            ModelLoaderBase loader = field(rail, RailResource.class, "modelLoaderBase");
            ConcurrentHashMap<String,NewOptimizedModelGroup> groups =
                field(loader, ModelLoaderBase.class, "nameToNewOptimizedModelGroup");
            var verts = new ArrayList<StoredVertexData>();
            for (var g : groups.values()) verts.addAll(vertices(g));
            check(!verts.isEmpty(), id+" empty mesh");
            double[] dims = switch(id) {
                case "curban_tram" -> new double[] {1.44,.008,.26428};
                case "curban_saddle" -> new double[] {.52,-1.20,.25};
                case "curban_sky" -> new double[] {.90,4,5.24};
                case "curban_maglev" -> new double[] {1.28,-.34,.35};
                case "curban_fast" -> new double[] {1.18,-1.42,.47};
                default -> throw new IllegalStateException(id+" unknown rail");
            };
            for (int axis=0;axis<3;axis++) {
                double lo=1e6, hi=-1e6;
                for (var v : verts) {
                    double p=axis==0?v.x():axis==1?v.y():v.z();
                    lo=Math.min(lo,p);
                    hi=Math.max(hi,p);
                    double n=v.normalX()*v.normalX()+v.normalY()*v.normalY()+v.normalZ()*v.normalZ();
                    check(n>.98 && n<1.02 && v.u()>=0 && v.u()<=1 && v.v()>=0 && v.v()<=1,id+" normal/UV");
                }
                check(Math.abs(lo-(axis==0?-dims[0]:axis==1?dims[1]:-.3))<.0001 &&
                      Math.abs(hi-(axis==0?dims[0]:axis==1?dims[2]:.3))<.0001,id+" bounds "+axis+" "+lo+".."+hi);
            }
            System.out.printf(Locale.ROOT,"%s rail style, %.2f block spacing, %d triangles%n",
                id, rail.getRepeatInterval(), verts.size()/3);
        }
    }

    static void run() throws Exception {
        var meta = JsonParser.parseString(Files.readString(root.resolve("pack.mcmeta"))).getAsJsonObject();
        check(meta.getAsJsonObject("pack").get("pack_format").getAsInt()==46, "Expected MC 1.21.4");
        var cfg = JsonParser.parseString(Files.readString(root.resolve("assets/mtr/mtr_custom_resources.json"))).getAsJsonObject();
        var specs = new LinkedHashMap<String,JsonObject>();
        for (var item : cfg.getAsJsonArray("vehicles")) {
            var spec = item.getAsJsonObject();
            String id = spec.get("id").getAsString();
            check(specs.put(id, spec)==null, "Duplicate " + id);
            // BVE playback depends on a running game. Check the target config separately.
            var sound = spec.remove("bveSoundBaseResource");
            if (sound!=null) check(!read("mtr:sounds/" + sound.getAsString() + "/sound.cfg").isBlank(), id);
        }
        var loaded = new ArrayList<VehicleResource>();
        var resources=new CustomResources(new JsonReader(cfg), id -> read(id.toString()));
        resources.iterateVehicles(loaded::add);
        check(!loaded.isEmpty() && loaded.size()==specs.size(), "MTR skipped vehicles");
        check(ModelLoaderBase.awaitParsing(60000), "MTR timed out");
        verifyRails(resources,cfg);
        for (var car : loaded) verify(car, specs.get(car.getId()));
        System.out.printf("OK. MTR parsed %d vehicles, %d textures checked.%n", loaded.size(), textures.size());
    }

    public static void main(String[] args) {
        if ("--curve".equals(args[0])) {
            var type=DoorAnimationType.PLUG_FAST;
            for(int j=0;j<=24;j++) {
                double time=j/48.;
                System.out.printf(Locale.ROOT,"%.8f %.8f%n",type.getDoorAnimationX(1.72,false,time)/16,
                        type.getDoorAnimationZ(16.,false,time,true)/16);
            }
            return;
        }
        Path pack = Path.of(args[0]);
        try (var zip = Files.isDirectory(pack) ? null : FileSystems.newFileSystem(pack)) {
            root = zip==null ? pack : zip.getPath("/");
            run();
        } catch (Throwable t) { t.printStackTrace(); System.exit(1); }
        System.exit(0); // End MTR's background loader threads.
    }
}
