// All-in-one offline loader test for MC 1.21.4 / MTR 4.1.0-beta.2.
// The launcher compiles the original per-series CheckMTR classes under
// distinct names. Only their detail checks run, never their separate loaders.
import java.nio.file.*;
import java.util.*;
import javax.imageio.ImageIO;
import org.mtr.core.serializer.JsonReader;
import org.mtr.libraries.com.google.gson.*;
import org.mtr.model.*;
import org.mtr.resource.ModelDisplayPart;
import org.mtr.resource.PartCondition;
import org.mtr.resource.RenderStage;
import org.joml.Vector3f;
import org.mtr.resource.CustomResources;
import org.mtr.resource.VehicleResource;

public final class CheckAll {
    static final String INDEX = "assets/mtr/mtr_custom_resources.json";
    static final Set<String> checked = new HashSet<>();
    static void require(boolean valid, String message) {
        if (!valid) throw new IllegalStateException(message);
    }

    // Insist that all series-owned references resolve inside the archive.
    // Also check secondary references (e.g. gangway textures in part files).
    static void references(Path root, JsonElement node) throws Exception {
        if (node.isJsonArray()) {
            for (var child : node.getAsJsonArray()) references(root, child);
        } else if (node.isJsonObject()) {
            for (var item : node.getAsJsonObject().entrySet()) {
                String key = item.getKey();
                if (key.endsWith("Resource") && !key.equals("bveSoundBaseResource")) {
                    String id = item.getValue().getAsString();
                    if (!checked.add(id)) continue;
                    require(id.matches("mtr:cn(rail|metro|urban)/[a-z0-9_./-]+") && !id.contains(".."), id);
                    var file = root.resolve("assets/" + id.replace(':','/'));
                    require(Files.isRegularFile(file) && Files.size(file)>0, "Missing asset " + id);
                    if (id.endsWith(".json")) references(root, JsonParser.parseString(Files.readString(file)));
                    if (id.endsWith(".obj")) {
                        try (var lines=Files.lines(file)) {
                            for (var entry:lines.takeWhile(s -> !s.startsWith("v ")).toList()) {
                                if (!entry.startsWith("mtllib "))continue;
                                require(entry.equals("mtllib coats.mtl"),id+" material");
                                require(Files.isRegularFile(file.resolveSibling("coats.mtl")),id+" material library");
                                checked.add(id.substring(0,id.lastIndexOf('/')+1)+"coats.mtl");
                            }
                        }
                    }
                } else references(root, item.getValue());
            }
        }
    }

    // Check the three actual vertices MTR will use, in metre coordinates,
    // against the two-axis rake of the fascia. Covers rear cabs and trams.
    static void fascia(String name, String bb, JsonObject mount, ModelDisplayPart d,
                       Vector3f tl, Vector3f tr, Vector3f bl) throws Exception {
        var el=JsonParser.parseString(bb).getAsJsonObject()
                .getAsJsonArray("elements").get(0).getAsJsonObject();
        var from=el.getAsJsonArray("from");
        var to=el.getAsJsonArray("to");
        require(to.get(0).getAsFloat()-from.get(0).getAsFloat()==d.width &&
                to.get(1).getAsFloat()-from.get(1).getAsFloat()==d.height,name+" facet size");
        var pos=mount.getAsJsonArray(d.flipped?"positionsFlipped":"positions").get(0).getAsJsonObject();
        var rot=el.getAsJsonArray("rotation");
        double a=Math.toRadians(rot.get(0).getAsDouble()), b=Math.toRadians(rot.get(1).getAsDouble());
        float sign=d.flipped?-1:1;
        var mid=new Vector3f(sign*pos.get("x").getAsFloat()/16,-pos.get("y").getAsFloat()/16,
                             -pos.get("z").getAsFloat()/16);
        var normal=new Vector3f((float)(sign*Math.cos(a)*Math.sin(b)),(float)Math.sin(a),
                                (float)(sign*Math.cos(a)*Math.cos(b)));
        var right=new Vector3f((float)(sign*Math.cos(b)),0,(float)(-sign*Math.sin(b)));
        var up=normal.cross(right,new Vector3f());
        var topLeft=mid.fma(.003125f,normal).fma(-d.width/32f,right).fma(d.height/32f,up);
        require(tl.distance(topLeft)<.0001 &&
                tr.distance(new Vector3f(tl).fma(d.width/16f,right))<.0001 &&
                bl.distance(new Vector3f(tl).fma(-d.height/16f,up))<.0001,
                name+" front display transform "+tl+" expected "+topLeft);
    }

    // Count the vertices AFTER writeCache. MTR never needs to instantiate
    // a hit volume as a drawn part. Door meshes have a separate cache.
    static void repeated(String name, String texture, JsonObject props, String placements,
                         Map<String,NewOptimizedModelGroup> groups,
                         Map<PartCondition,NewOptimizedModelGroup> body, boolean cab) throws Exception {
        // A misspelled material name silently falls back to a white texture.
        // Check the exact texture key on every parsed group including door glass.
        for(var g:groups.values()) {
            Map<?,Map<?,List<StoredVertexData>>> data=CheckRail.field(g,NewOptimizedModelGroup.class,
                    "storedVertexConsumersForRenderStageAndTexture");
            for(var stage:data.values())for(var entry:stage.entrySet()) {
                require(texture.equals(entry.getKey().toString()),name+" resolved "+entry.getKey()+" expected "+texture);
                require(entry.getValue().get(0).color().getRGB()==-1,name+" unexpected diffuse tint");
            }
        }
        var defs=JsonParser.parseString(placements).getAsJsonObject();
        var uses=new HashMap<String,Integer>();
        for (var entry:defs.getAsJsonArray("positionDefinitions")) {
            var e=entry.getAsJsonObject();
            int count=0;
            for (String key:List.of("positions","positionsFlipped"))
                if (e.has(key)) count+=e.getAsJsonArray(key).size();
            require(count>0 && uses.put(e.get("name").getAsString(),count)==null,name+" duplicate placement");
        }
        // All lamps are native, including the cab indicators and door LEDs.
        // Each must resolve in its own state in the parser's merged cache.
        var totals=new EnumMap<PartCondition,Long>(PartCondition.class);
        var lamps=new HashMap<String,Set<String>>();
        boolean doors=false, back=false;
        for (var item:props.getAsJsonArray("parts")) {
            var part=item.getAsJsonObject();
            if(part.has("doorAnimationType")) { doors=true; continue; }
            if(part.has("type"))continue;
            var condition=part.has("condition")
                    ?PartCondition.valueOf(part.get("condition").getAsString()):PartCondition.NORMAL;
            int copies=0;
            for (var ref:part.getAsJsonArray("positionDefinitions"))
                copies+=uses.get(ref.getAsString());
            for (var key:part.getAsJsonArray("names")) {
                String group=key.getAsString();
                if(group.equals("body"))
                    back=part.getAsJsonArray("positionDefinitions").get(0).getAsString().equals("back");
                totals.merge(condition,(long)copies*size(groups.get(group)),Long::sum);
                if(condition==PartCondition.NORMAL)continue;
                require(part.get("renderStage").getAsString().equals("ALWAYS_ON_LIGHT") &&
                        CheckRail.hasStage(body.get(condition),RenderStage.ALWAYS_ON_LIGHT),
                        name+" dark indicator "+group);
                require(lamps.computeIfAbsent(group,k->new HashSet<>()).add(condition.name()),
                        name+" duplicate condition "+condition+" on "+group);
            }
        }
        require(totals.keySet().equals(body.keySet()),name+" native part conditions "+body.keySet());
        for(var entry:totals.entrySet()) {
            int n=size(body.get(entry.getKey()));
            require(entry.getValue()==n,name+" "+entry.getKey()+" expanded "+n+
                    " vertices, expected "+entry.getValue());
        }
        var expected=new HashMap<String,Set<String>>();
        if(doors)expected.put("entrylit",Set.of("DOORS_OPENED"));
        if(cab) {
            String forward=back?"ON_ROUTE_BACKWARDS":"ON_ROUTE_FORWARDS";
            String reverse=back?"ON_ROUTE_FORWARDS":"ON_ROUTE_BACKWARDS";
            expected.put("headlight",Set.of(forward));
            expected.put("taillight",Set.of(reverse,"AT_DEPOT"));
            expected.put("cabforward",Set.of(forward));
            expected.put("cabreverse",Set.of(reverse));
            expected.put("cabdepot",Set.of("AT_DEPOT"));
            expected.put("cabopen",Set.of("DOORS_OPENED"));
            expected.put("cabclosed",Set.of("DOORS_CLOSED"));
        }
        require(lamps.equals(expected),name+" conditions "+lamps+" expected "+expected);
    }
    private static int size(NewOptimizedModelGroup g) throws Exception {
        Map<?,Map<?,List<StoredVertexData>>> data=CheckRail.field(g,NewOptimizedModelGroup.class,
                "storedVertexConsumersForRenderStageAndTexture");
        int n=0;
        for(var stage:data.values())for(var list:stage.values())n+=list.size();
        return n;
    }

    // Compare 25 samples on every supported motion to the actual MTR evaluator.
    static void verifyDoorCurve() {
        for(String name:List.of("PLUG_FAST","PLUG_SLOW_2","STANDARD")) {
            var type = org.mtr.resource.DoorAnimationType.valueOf(name);
            boolean pocket=name.equals("STANDARD");
            for(int i=0;i<=24;i++) {
                double time = i*(name.equals("PLUG_SLOW_2")?.75:.5)/24;
                for(double swing : new double[]{-1.72,-1.68,1.68,1.72}) {
                    double lateral = pocket?0:Math.copySign(.05+Math.abs(swing)*Math.min(1,20*time),swing)/16;
                    require(Math.abs(type.getDoorAnimationX(swing,false,time)/16-lateral)<1e-7,
                            name+" lateral travel "+i+" differs from viewer");
                }
                double longitudinal = pocket?(1-Math.cos(i*Math.PI/24))/2:Math.sin(i*Math.PI/48);
                require(Math.abs(type.getDoorAnimationZ(16.,false,time,true)/16-longitudinal)<1e-7,
                        name+" sample "+i+" differs from viewer");
            }
        }
    }

    static void verify(Path root, boolean subset) throws Exception {
        verifyDoorCurve();
        CheckRail.root = CheckMetro.root = CheckUrban.root = root;
        var meta = JsonParser.parseString(Files.readString(root.resolve("pack.mcmeta"))).getAsJsonObject();
        require(meta.getAsJsonObject("pack").get("pack_format").getAsInt()==46, "Expected MC 1.21.4");
        try (var in = Files.newInputStream(root.resolve("pack.png"))) {
            var icon = ImageIO.read(in);
            require(icon!=null && icon.getWidth()==icon.getHeight(), "Invalid pack icon");
        }
        var cfg = JsonParser.parseString(Files.readString(root.resolve(INDEX))).getAsJsonObject();
        int railCount = cfg.getAsJsonArray("rails").size();
        require(subset ? railCount <= 5 : railCount == 5, "Unexpected track style count");
        var specs = new HashMap<String,JsonObject>();
        var sounds = new TreeSet<String>();
        for (var item : cfg.getAsJsonArray("vehicles")) {
            var spec = item.getAsJsonObject();
            String id = spec.get("id").getAsString();
            require(specs.put(id, spec)==null, "Duplicate vehicle " + id);
            String credit = spec.get("description").getAsString();
            require(credit.contains("powered by xingzihai") &&
                    credit.contains("https://github.com/xingzihai/MTR-China-Trains"),
                    "Missing author or repository on " + id);
            // The actual BVE audio engine needs an active game, so check the
            // referenced mod sound.cfg separately before parsing the vehicles.
            var snd = spec.remove("bveSoundBaseResource");
            if (snd!=null && sounds.add(snd.getAsString()))
                require(!CheckRail.read("mtr:sounds/"+snd.getAsString()+"/sound.cfg").isBlank(), id);
        }
        boolean precision=meta.getAsJsonObject("pack").get("description").getAsString().contains("Precision");
        int fleet=precision ? 634 : 626;
        if(precision && !subset) require(specs.keySet().containsAll(Set.of(
                "cn_cr400af_access","cn_cr400bf_access","cn_tw700t_short","cn_tw700t_express_panto",
                "cn_tw700t_family","cn_tw700t_access","cn_emu3000_access_panto","cn_emu3000_family_panto")),
                "Precision interior variants missing");
        require(subset ? !specs.isEmpty() && specs.size()<=fleet : specs.size()==fleet, "Incorrect vehicle count");
        references(root,cfg);
        System.out.printf("Index contains %d vehicles, %d unique assets and %d sound configurations.%n",
                specs.size(),checked.size(),sounds.size());

        // The native parser is given the whole index in a single invocation.
        var resources = new CustomResources(new JsonReader(cfg), id -> CheckRail.read(id.toString()));
        var loaded = new ArrayList<VehicleResource>();
        resources.iterateVehicles(loaded::add);
        require(loaded.size()==specs.size(), "MTR skipped vehicles");
        require(ModelLoaderBase.awaitParsing(300000), "MTR timed out");
        if (railCount>0) CheckUrban.verifyRails(resources,cfg);
        int railway=0, metro=0, urban=0;
        for (var car : loaded) {
            var id = car.getId();
            var spec = specs.remove(id);
            require(spec!=null, "Unknown or duplicate vehicle " + id);
            if (id.startsWith("cn_")) { CheckRail.verify(car,spec); railway++; }
            else if (id.startsWith("cmetro_")) { CheckMetro.verify(car,spec); metro++; }
            else if (id.startsWith("curban_")) { CheckUrban.verify(car,spec); urban++; }
            else throw new IllegalStateException("Unknown vehicle series " + id);
        }
        require(specs.isEmpty(), "Unloaded vehicles");
        require(subset ? railway<=fleet-400 && metro<=249 && urban<=151 :
                railway==fleet-400 && metro==249 && urban==151, "Wrong vehicle split");
        Set<String> textures = new HashSet<>(CheckRail.textures);
        textures.addAll(CheckMetro.textures);
        textures.addAll(CheckUrban.textures);
        System.out.printf("OK. MTR parsed %d vehicles (Rail %d, Metro %d, Urban %d), %d rail styles and %d textures from one combined index.%n",
                loaded.size(),railway,metro,urban,railCount,textures.size());
    }

    public static void main(String[] args) {
        try (var zip = FileSystems.newFileSystem(Path.of(args[0]))) {
            require(args.length==1 || (args.length==2 && args[1].equals("--subset")),
                    "Usage: CheckAll pack.zip [--subset]");
            verify(zip.getPath("/"), args.length==2);
        } catch (Throwable error) {
            error.printStackTrace();
            System.exit(1);
        }
        System.exit(0); // End MTR's background loader threads.
    }
}
