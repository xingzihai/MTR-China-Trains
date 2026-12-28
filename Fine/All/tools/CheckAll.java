// All-in-one offline loader test for MC 1.21.4 / MTR 4.1.0-beta.2.
// The launcher compiles the original per-series CheckMTR classes under
// distinct names. Only their detail checks run, never their separate loaders.
import java.nio.file.*;
import java.util.*;
import javax.imageio.ImageIO;
import org.mtr.core.serializer.JsonReader;
import org.mtr.libraries.com.google.gson.*;
import org.mtr.model.ModelLoaderBase;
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
                } else references(root, item.getValue());
            }
        }
    }

    static void verify(Path root) throws Exception {
        CheckRail.root = CheckMetro.root = CheckUrban.root = root;
        var meta = JsonParser.parseString(Files.readString(root.resolve("pack.mcmeta"))).getAsJsonObject();
        require(meta.getAsJsonObject("pack").get("pack_format").getAsInt()==46, "Expected MC 1.21.4");
        try (var in = Files.newInputStream(root.resolve("pack.png"))) {
            var icon = ImageIO.read(in);
            require(icon!=null && icon.getWidth()==icon.getHeight(), "Invalid pack icon");
        }
        var cfg = JsonParser.parseString(Files.readString(root.resolve(INDEX))).getAsJsonObject();
        require(cfg.getAsJsonArray("rails").size()==5, "Expected five track styles");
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
        require(specs.size()==626, "Expected 626 vehicle entries");
        references(root,cfg);
        System.out.printf("Index contains %d vehicles, %d unique assets and %d built-in sound configurations.%n",
                specs.size(),checked.size(),sounds.size());

        // The native parser is given the whole index in a single invocation.
        var resources = new CustomResources(new JsonReader(cfg), id -> CheckRail.read(id.toString()));
        var loaded = new ArrayList<VehicleResource>();
        resources.iterateVehicles(loaded::add);
        require(loaded.size()==specs.size(), "MTR skipped vehicles");
        require(ModelLoaderBase.awaitParsing(300000), "MTR timed out");
        CheckUrban.verifyRails(resources,cfg);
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
        require(specs.isEmpty() && railway==226 && metro==249 && urban==151, "Wrong vehicle split");
        Set<String> textures = new HashSet<>(CheckRail.textures);
        textures.addAll(CheckMetro.textures);
        textures.addAll(CheckUrban.textures);
        System.out.printf("OK. MTR parsed %d vehicles (Rail %d, Metro %d, Urban %d), 5 rail styles and %d textures from one combined index.%n",
                loaded.size(),railway,metro,urban,textures.size());
    }

    public static void main(String[] args) {
        try (var zip = FileSystems.newFileSystem(Path.of(args[0]))) {
            verify(zip.getPath("/"));
        } catch (Throwable error) {
            error.printStackTrace();
            System.exit(1);
        }
        System.exit(0); // End MTR's background loader threads.
    }
}
