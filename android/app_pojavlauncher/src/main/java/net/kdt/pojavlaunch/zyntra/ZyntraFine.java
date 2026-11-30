package net.kdt.pojavlaunch.zyntra;

import android.content.Context;
import android.graphics.Bitmap;
import android.graphics.BitmapFactory;

import net.kdt.pojavlaunch.prefs.LauncherPreferences;

import org.json.JSONArray;

import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.FileOutputStream;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.zip.ZipEntry;
import java.util.zip.ZipOutputStream;

/**
 * Horizon OptiFine on the phone, as Zyntra Fine on the PC (src/horizon.rs `apply_fine`): video
 * settings in options.txt and horizon-graphics.txt of Horizon's folder, and connected glass
 * (hz_mods.rs `glass_pack`), made from the game's own glass textures.
 */
public final class ZyntraFine {
    public static final String SELECTED = "zyntra_fine_selected";
    public static final String PRESET = "zyntra_fine_preset";
    public static final String[] PRESETS = {"Быстро", "Баланс", "Красиво"};
    private static final String GLASS = "ZyntraGlass.zip";
    private static final String GLASS_VERSION = "4";
    private static final String[] COLORS = {"white", "orange", "magenta", "light_blue", "yellow", "lime", "pink", "gray",
            "light_gray", "cyan", "purple", "blue", "brown", "green", "red", "black"};

    private ZyntraFine() {
    }

    public static boolean selected() {
        return LauncherPreferences.DEFAULT_PREF.getBoolean(SELECTED, false);
    }

    public static int preset() {
        return LauncherPreferences.DEFAULT_PREF.getInt(PRESET, 1);
    }

    /** Before Horizon starts: the preset and the glass with OptiFine, the glass off without. */
    public static void apply(Context ctx, boolean fine) {
        File game = ctx.getFilesDir();
        try {
            File options = new File(game, "options.txt");
            if (fine) {
                int p = preset();
                String rd = new String[]{"6", "8", "12"}[p];
                String sim = new String[]{"5", "6", "8"}[p];
                String b = p == 0 ? "false" : "true";
                Map<String, String> o = new HashMap<>();
                o.put("renderDistance", rd);
                o.put("simulationDistance", sim);
                o.put("maxFps", p == 2 ? "90" : "60");
                o.put("enableVsync", "false");
                o.put("ao", b);
                o.put("mipmapLevels", p == 0 ? "0" : "2");
                o.put("renderClouds", p == 0 ? "\"false\"" : p == 1 ? "\"fast\"" : "\"true\"");
                o.put("entityShadows", b);
                o.put("cutoutLeaves", p == 2 ? "true" : "false");
                o.put("biomeBlendRadius", p == 0 ? "0" : p == 1 ? "1" : "2");
                o.put("particles", p == 0 ? "2" : "1");
                o.put("graphicsPreset", "\"custom\"");
                setKeys(options, o);
                Map<String, String> g = new HashMap<>();
                g.put("preset", "custom");
                g.put("chunkUpdates", p == 0 ? "2" : p == 1 ? "4" : "8");
                g.put("uploadBudgetKiB", p == 0 ? "512" : p == 1 ? "1024" : "2048");
                g.put("animatedTextures", b);
                g.put("resolutionScale", p == 0 ? "75" : "100");
                g.put("entityCulling", "true");
                g.put("caveCulling", "true");
                g.put("leafCulling", p == 2 ? "off" : "solid");
                setKeys(new File(game, "horizon-graphics.txt"), g);
                File pack = new File(game, "resourcepacks/" + GLASS);
                File stamp = new File(game, "resourcepacks/ZyntraGlass.version");
                File blocks = new File(game, "resources/assets/minecraft/textures/block");
                if ((!pack.exists() || !GLASS_VERSION.equals(read(stamp))) && blocks.isDirectory()) {
                    writeGlass(blocks, pack);
                    Files.write(stamp.toPath(), GLASS_VERSION.getBytes(StandardCharsets.UTF_8));
                }
                if (pack.exists()) setPack(options, "file/" + GLASS, true);
                android.util.Log.i("ZyntraFine", "glass: textures " + blocks.isDirectory() + ", pack " + pack.exists()
                        + " (" + pack.length() + " B), stamp " + read(stamp) + ", options " + read(options).contains("file/" + GLASS));
            } else {
                setPack(options, "file/" + GLASS, false);
            }
        } catch (Exception e) {
            android.util.Log.e("ZyntraFine", "apply failed", e);
        }
    }

    private static String read(File f) {
        try {
            return new String(Files.readAllBytes(f.toPath()), StandardCharsets.UTF_8).trim();
        } catch (Exception e) {
            return "";
        }
    }

    /** `key:value` lines, replaced or added, as horizon::set_keys on the PC. */
    static void setKeys(File file, Map<String, String> keys) throws Exception {
        List<String> lines = file.exists() ? new ArrayList<>(Files.readAllLines(file.toPath(), StandardCharsets.UTF_8)) : new ArrayList<>();
        Map<String, String> left = new HashMap<>(keys);
        for (int i = 0; i < lines.size(); i++) {
            int c = lines.get(i).indexOf(':');
            if (c <= 0) continue;
            String k = lines.get(i).substring(0, c);
            if (left.containsKey(k)) lines.set(i, k + ":" + left.remove(k));
        }
        for (Map.Entry<String, String> e : left.entrySet()) lines.add(e.getKey() + ":" + e.getValue());
        file.getParentFile().mkdirs();
        Files.write(file.toPath(), lines, StandardCharsets.UTF_8);
    }

    /** Adds the pack to (or takes it out of) `resourcePacks`, last = on top. */
    static void setPack(File options, String entry, boolean on) throws Exception {
        List<String> lines = options.exists() ? new ArrayList<>(Files.readAllLines(options.toPath(), StandardCharsets.UTF_8)) : new ArrayList<>();
        int at = -1;
        for (int i = 0; i < lines.size(); i++) if (lines.get(i).startsWith("resourcePacks:")) at = i;
        JSONArray list = at >= 0 ? new JSONArray(lines.get(at).substring("resourcePacks:".length())) : new JSONArray().put("vanilla");
        JSONArray out = new JSONArray();
        for (int i = 0; i < list.length(); i++) if (!entry.equals(list.optString(i))) out.put(list.optString(i));
        if (on) out.put(entry);
        String line = "resourcePacks:" + out;
        if (at >= 0) lines.set(at, line);
        else lines.add(line);
        options.getParentFile().mkdirs();
        Files.write(options.toPath(), lines, StandardCharsets.UTF_8);
    }

    // ---- connected glass, as hz_mods.rs on the PC ----

    private static void writeGlass(File blocks, File pack) throws Exception {
        pack.getParentFile().mkdirs();
        try (ZipOutputStream zip = new ZipOutputStream(new FileOutputStream(pack))) {
            zip.putNextEntry(new ZipEntry("pack.mcmeta"));
            zip.write("{\"pack\":{\"description\":\"Zyntra: connected glass\",\"pack_format\":15,\"supported_formats\":[15,999],\"min_format\":15,\"max_format\":999}}".getBytes(StandardCharsets.UTF_8));
            zip.closeEntry();
            List<String[]> kinds = new ArrayList<>();
            kinds.add(new String[]{"glass", "glass_pane"});
            for (String c : COLORS) kinds.add(new String[]{c + "_stained_glass", c + "_stained_glass_pane"});
            for (String[] k : kinds) {
                Bitmap tex = BitmapFactory.decodeFile(new File(blocks, k[0] + ".png").getAbsolutePath());
                if (tex == null) continue;
                String folder = "assets/minecraft/optifine/ctm/" + k[0] + "/";
                Bitmap[] tiles = tiles(tex);
                for (int i = 0; i < tiles.length; i++) {
                    ByteArrayOutputStream png = new ByteArrayOutputStream();
                    tiles[i].compress(Bitmap.CompressFormat.PNG, 100, png);
                    zip.putNextEntry(new ZipEntry(folder + i + ".png"));
                    zip.write(png.toByteArray());
                    zip.closeEntry();
                }
                zip.putNextEntry(new ZipEntry(folder + k[0] + ".properties"));
                zip.write(("matchBlocks=" + k[0] + " " + k[1] + "\nmethod=ctm_compact\ntiles=0-4\nconnect=block\n").getBytes(StandardCharsets.UTF_8));
                zip.closeEntry();
            }
        }
    }

    /** Horizon's ctm_compact order: every border, none, left and right borders, top and bottom
     *  borders, only the corner dots. A removed frame takes the glass's commonest inner colour. */
    private static Bitmap[] tiles(Bitmap tex) {
        int w = tex.getWidth(), h = tex.getHeight(), edge = Math.max(1, w / 16);
        Map<Integer, Integer> counts = new HashMap<>();
        for (int y = edge; y < h - edge; y++)
            for (int x = edge; x < w - edge; x++) counts.merge(tex.getPixel(x, y), 1, Integer::sum);
        int fill = 0, best = -1;
        for (Map.Entry<Integer, Integer> e : counts.entrySet()) if (e.getValue() > best) {
            best = e.getValue();
            fill = e.getKey();
        }
        Bitmap[] out = new Bitmap[5];
        for (int t = 0; t < 5; t++) {
            Bitmap b = tex.copy(Bitmap.Config.ARGB_8888, true);
            for (int y = 0; y < h; y++) {
                for (int x = 0; x < w; x++) {
                    boolean sx = x < edge || x >= w - edge, sy = y < edge || y >= h - edge;
                    if (!sx && !sy) continue;
                    boolean keep = t == 0 || (t == 2 && sx) || (t == 3 && sy) || (t == 4 && sx && sy);
                    if (!keep) b.setPixel(x, y, fill);
                }
            }
            out[t] = b;
        }
        return out;
    }
}
