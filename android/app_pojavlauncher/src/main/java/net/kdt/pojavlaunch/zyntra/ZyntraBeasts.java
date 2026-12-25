package net.kdt.pojavlaunch.zyntra;

import android.content.Context;

import org.json.JSONArray;
import org.json.JSONObject;

import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collections;
import java.util.List;
import java.util.zip.ZipEntry;
import java.util.zip.ZipFile;
import java.util.zip.ZipInputStream;

/** Zyntra Beasts, the content mod made for Horizon (mods-src/zyntra_beasts), as hz_mods.rs on the
 *  PC: unpacked into horizon-mods/, switched in horizon-mods.txt, and the worlds that play with it. */
final class ZyntraBeasts {
    static final String ID = "zyntra_beasts";
    /** Packed by build.gradle. */
    private static final String ZIP = ID + ".zip";
    private static final String MANIFEST = "horizon-mod.toml";
    /** Horizon writes a world's mods here when it makes the world, and opens it with these. */
    private static final String WORLD_MODS = "horizon-content.json";

    private ZyntraBeasts() {
    }

    private static File dir(Context ctx) {
        return new File(ctx.getFilesDir(), "horizon-mods/" + ID);
    }

    private static File switches(Context ctx) {
        return new File(ctx.getFilesDir(), "horizon-mods.txt");
    }

    static String text(File f) {
        try {
            return new String(Files.readAllBytes(f.toPath()), StandardCharsets.UTF_8);
        } catch (IOException e) {
            return "";
        }
    }

    /** `key = "value"` of a manifest. */
    private static String value(String manifest, String key) {
        for (String line : manifest.split("\n")) {
            int is = line.indexOf('=');
            if (is > 0 && line.substring(0, is).trim().equals(key)) return line.substring(is + 1).trim().replace("\"", "");
        }
        return "";
    }

    private static String version(String manifest) {
        return value(manifest, "version");
    }

    static boolean installed(Context ctx) {
        return new File(dir(ctx), MANIFEST).exists();
    }

    /** Installed, but not the version this launcher carries. */
    static boolean outdated(Context ctx) {
        return installed(ctx) && !current(ctx, ZIP, MANIFEST, dir(ctx));
    }

    /** Whether `dir` holds the version of the packed `asset` that this launcher carries. */
    static boolean current(Context ctx, String asset, String manifest, File dir) {
        try (ZipInputStream zip = new ZipInputStream(ctx.getAssets().open(asset))) {
            for (ZipEntry e; (e = zip.getNextEntry()) != null; )
                if (e.getName().equals(manifest)) return version(new String(read(zip), StandardCharsets.UTF_8)).equals(version(text(new File(dir, manifest))));
        } catch (IOException ignored) {
        }
        return true;
    }

    private static byte[] read(InputStream in) throws IOException {
        ByteArrayOutputStream out = new ByteArrayOutputStream();
        byte[] buf = new byte[16384];
        for (int n; (n = in.read(buf)) > 0; ) out.write(buf, 0, n);
        return out.toByteArray();
    }

    static void unpack(Context ctx) throws IOException {
        unpack(ctx, ZIP, dir(ctx));
    }

    /** Unpacks an asset in place of what was in `dir`. Beside the folder first, so that a full disk
     *  or a killed app leaves no half of a mod for the game to refuse. */
    static void unpack(Context ctx, String asset, File dir) throws IOException {
        File part = new File(ctx.getFilesDir(), "." + asset + ".part");
        delete(part);
        String top = part.getCanonicalPath() + File.separator;
        try (ZipInputStream zip = new ZipInputStream(ctx.getAssets().open(asset))) {
            for (ZipEntry e; (e = zip.getNextEntry()) != null; ) {
                File target = new File(part, e.getName());
                if (!target.getCanonicalPath().startsWith(top)) throw new IOException(e.getName());
                if (e.isDirectory()) continue;
                target.getParentFile().mkdirs();
                try (OutputStream out = new FileOutputStream(target)) {
                    byte[] buf = new byte[16384];
                    for (int n; (n = zip.read(buf)) > 0; ) out.write(buf, 0, n);
                }
            }
        }
        delete(dir);
        dir.getParentFile().mkdirs();
        if (!part.renameTo(dir)) throw new IOException("не удалось положить файлы в папку Horizon");
    }

    static void remove(Context ctx) throws Exception {
        delete(dir(ctx));
        setOn(ctx, false);
    }

    private static void delete(File f) {
        File[] inside = Files.isSymbolicLink(f.toPath()) ? null : f.listFiles();
        if (inside != null) for (File i : inside) delete(i);
        f.delete();
    }

    static boolean isOn(Context ctx) {
        return ("\n" + text(switches(ctx)) + "\n").replace("\r", "").contains("\nmod." + ID + ":true\n");
    }

    static void setOn(Context ctx, boolean on) throws Exception {
        ZyntraFine.setKeys(switches(ctx), Collections.singletonMap("mod." + ID, String.valueOf(on)));
    }

    private static File save(Context ctx, String world) {
        return new File(ctx.getFilesDir(), "saves/" + world);
    }

    /** Horizon's worlds, the last played first. */
    static List<String> worlds(Context ctx) {
        File[] all = new File(ctx.getFilesDir(), "saves").listFiles(f -> new File(f, "level.dat").exists());
        if (all == null) return new ArrayList<>();
        Arrays.sort(all, (a, b) -> Long.compare(new File(b, "level.dat").lastModified(), new File(a, "level.dat").lastModified()));
        List<String> names = new ArrayList<>();
        for (File f : all) names.add(f.getName());
        return names;
    }

    /** The mods a world keeps; one without a list takes the switched on ones when it opens. */
    private static List<String> worldMods(Context ctx, File world) {
        try {
            JSONArray list = new JSONObject(text(new File(world, WORLD_MODS))).getJSONArray("mods");
            List<String> mods = new ArrayList<>();
            for (int i = 0; i < list.length(); i++) mods.add(list.getString(i));
            return mods;
        } catch (Exception none) {
            return contentMods(ctx, true);
        }
    }

    /** The installed mods that add blocks or items, or those of them that are on. They belong to
     *  worlds, and a server takes only players with the same ones. */
    private static List<String> contentMods(Context ctx, boolean onlyOn) {
        List<String> mods = new ArrayList<>();
        String switches = "\n" + text(switches(ctx)).replace("\r", "") + "\n";
        File[] all = new File(ctx.getFilesDir(), "horizon-mods").listFiles();
        if (all != null) for (File f : all) {
            String id = "";
            boolean content = false;
            if (f.isDirectory()) {
                id = value(text(new File(f, MANIFEST)), "id");
                content = new File(f, "data/" + id + "/horizon/block").isDirectory() || new File(f, "data/" + id + "/horizon/item").isDirectory();
            } else if (f.getName().endsWith(".hmod")) {
                try (ZipFile zip = new ZipFile(f)) {
                    id = value(new String(read(zip.getInputStream(zip.getEntry(MANIFEST))), StandardCharsets.UTF_8), "id");
                    for (ZipEntry e : Collections.list(zip.entries()))
                        content |= e.getName().startsWith("data/" + id + "/horizon/block/") || e.getName().startsWith("data/" + id + "/horizon/item/");
                } catch (Exception broken) {
                    continue;
                }
            }
            if (content && (!onlyOn || switches.contains("\nmod." + id + ":true\n"))) mods.add(id);
        }
        Collections.sort(mods);
        return mods;
    }

    /** Before Horizon starts: the mod as this launcher carries it, and the mods to start with.
     *  `server`: the ones of the server to join, null for the player's own choice. The switches
     *  stay as they are: Horizon starts with the mods of the last world (last-content.json) as
     *  long as the switches are the same as then. */
    static void beforeStart(Context ctx, List<String> server) throws Exception {
        if (outdated(ctx) || server != null && server.contains(ID) && !installed(ctx)) unpack(ctx);
        File last = new File(ctx.getFilesDir(), "last-content.json");
        if (server == null) {
            if (text(last).contains("for_server")) last.delete();
            return;
        }
        List<String> mods = contentMods(ctx, false);
        mods.retainAll(server);
        JSONObject start = new JSONObject().put("mods", new JSONArray(mods)).put("enabled", new JSONArray(contentMods(ctx, true))).put("for_server", true);
        Files.write(last.toPath(), start.toString().getBytes(StandardCharsets.UTF_8));
    }

    /** Whether beforeStart has files to unpack, which takes a moment. */
    static boolean unpacks(Context ctx, List<String> server) {
        return outdated(ctx) || server != null && server.contains(ID) && !installed(ctx);
    }

    /** The mod for this phone's own server, when its world plays with it; gives the server's mods
     *  as friends are told them. */
    static JSONArray forServer(Context ctx, File server, File world) throws Exception {
        boolean with = worldMods(ctx, world).contains(ID);
        File dir = new File(server, "horizon-mods/" + ID);
        if (!with) delete(dir);
        else if (!current(ctx, ZIP, MANIFEST, dir)) unpack(ctx, ZIP, dir);
        Files.write(new File(server, "horizon-mods.txt").toPath(), ("mod." + ID + ":" + with + "\n").getBytes(StandardCharsets.UTF_8));
        JSONArray mods = new JSONArray();
        if (with) mods.put(new JSONObject().put("id", ID).put("name", "Zyntra Beasts"));
        return mods;
    }

    /** The server has made or opened `world` with the mod: the world keeps it, as single-player's do. */
    static void keep(File world) throws Exception {
        File list = new File(world, WORLD_MODS);
        if (!list.exists()) Files.write(list.toPath(), new JSONObject().put("mods", new JSONArray().put(ID)).toString(2).getBytes(StandardCharsets.UTF_8));
    }

    static boolean worldHas(Context ctx, String world) {
        return worldMods(ctx, save(ctx, world)).contains(ID);
    }

    /** Adds the mod to a world made without it, or takes it out. */
    static void setWorld(Context ctx, String world, boolean on) throws Exception {
        List<String> mods = worldMods(ctx, save(ctx, world));
        mods.remove(ID);
        if (on) mods.add(ID);
        Collections.sort(mods);
        byte[] json = new JSONObject().put("mods", new JSONArray(mods)).toString(2).getBytes(StandardCharsets.UTF_8);
        Files.write(new File(save(ctx, world), WORLD_MODS).toPath(), json);
        // This phone's server has its own copy of the world.
        File onServer = new File(ctx.getFilesDir(), "horizon-server/" + world);
        if (new File(onServer, "level.dat").exists()) Files.write(new File(onServer, WORLD_MODS).toPath(), json);
    }
}
