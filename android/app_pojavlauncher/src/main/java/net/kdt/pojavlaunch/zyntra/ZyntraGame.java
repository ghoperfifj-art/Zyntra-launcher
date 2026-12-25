package net.kdt.pojavlaunch.zyntra;

import android.content.Context;
import android.content.Intent;
import android.os.Handler;
import android.os.Looper;
import android.widget.Toast;

import net.kdt.pojavlaunch.Tools;
import net.kdt.pojavlaunch.prefs.LauncherPreferences;

import org.json.JSONArray;

import java.io.File;
import java.io.FileOutputStream;
import java.io.InputStream;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.util.ArrayList;
import java.util.List;
import java.util.zip.ZipEntry;
import java.util.zip.ZipOutputStream;

/** Starting the games the way Zyntra for PC does: Horizon with the nickname, skin and friend's
 *  server; Java versions with the skin as a resource pack and the brightness. */
public final class ZyntraGame {
    public static final String SKIN_SLIM = "zyntra_skin_slim";

    private ZyntraGame() {
    }

    /** The nickname as Horizon's chosen offline name (horizon-player.txt): its title screen and
     *  single player read it there, not from --name (as horizon.rs on the PC). */
    private static void setPlayerName(Context ctx, String nick) {
        try {
            File file = new File(ctx.getFilesDir(), "horizon-player.txt");
            StringBuilder out = new StringBuilder("name:").append(nick).append("\nchosen:true\n");
            if (file.exists()) {
                for (String line : java.nio.file.Files.readAllLines(file.toPath(), java.nio.charset.StandardCharsets.UTF_8))
                    if (!line.startsWith("name:") && !line.startsWith("chosen:") && !line.isEmpty()) out.append(line).append('\n');
            }
            java.nio.file.Files.write(file.toPath(), out.toString().getBytes(java.nio.charset.StandardCharsets.UTF_8));
        } catch (Exception ignored) {
        }
    }

    public static File skinFile(Context ctx) {
        return new File(ctx.getFilesDir(), "zyntra_skin.png");
    }

    /** Horizon (Starling) reads its arguments from horizon-args.txt in the app's files: one
     *  argument or NAME=value per line. The nickname (ZYNTRA_NICK makes the patched setup play
     *  offline with it), the skin, and the server to join, if any. */
    public static void startHorizon(Context ctx, String server) {
        startHorizon(ctx, server, null);
    }

    /** `mods`: the content mods of that server, which its players have to have too. */
    public static void startHorizon(Context ctx, String server, List<String> mods) {
        ZyntraFine.apply(ctx, ZyntraFine.selected());
        StringBuilder args = new StringBuilder("# Written by Zyntra before each start.\n");
        String nick = ZyntraHome.nick();
        if (!nick.isEmpty()) setPlayerName(ctx, nick);
        if (!nick.isEmpty()) args.append("ZYNTRA_NICK=").append(nick).append("\n--name\n").append(nick).append('\n');
        // Friends' skins on their players, on servers that send none (FriendsHub fetches them).
        args.append("ZYNTRA_FRIEND_SKINS=").append(FriendsHub.get(ctx).skinsDir.getAbsolutePath()).append('\n');
        File skin = skinFile(ctx);
        if (skin.exists()) {
            args.append("HORIZON_OFFLINE_SKIN=").append(skin.getAbsolutePath()).append('\n');
            args.append("HORIZON_OFFLINE_SKIN_MODEL=").append(LauncherPreferences.DEFAULT_PREF.getBoolean(SKIN_SLIM, false) ? "slim" : "classic").append('\n');
        }
        if (server != null) args.append("--server\n").append(server).append('\n');
        try (FileOutputStream out = new FileOutputStream(new File(ctx.getFilesDir(), "horizon-args.txt"))) {
            out.write(args.toString().getBytes(StandardCharsets.UTF_8));
        } catch (Exception ignored) {
        }
        Context app = ctx.getApplicationContext();
        List<String> needed = server != null && mods == null ? new ArrayList<>() : mods;
        Handler main = new Handler(Looper.getMainLooper());
        new Thread(() -> {
            try {
                if (ZyntraBeasts.unpacks(app, needed)) main.post(() -> Toast.makeText(app, "Готовлю Zyntra Beasts…", Toast.LENGTH_SHORT).show());
                ZyntraBeasts.beforeStart(app, needed);
                ZyntraLight.update(app);
            } catch (Exception e) {
                android.util.Log.e("ZyntraGame", "mods before the start", e);
            }
            main.post(() -> ctx.startActivity(new Intent().setClassName(ctx, "io.github.juanluci.starling.LauncherActivity")
                    .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)));
        }).start();
    }

    /** Before a Java version starts: the skin pack and the brightness, in the game folder. */
    public static void prepareJava(Context ctx) {
        try {
            File game = Tools.getGameDirPath(ZyntraHome.profile());
            File pack = new File(game, "resourcepacks/ZyntraSkin.zip");
            File skin = skinFile(ctx);
            if (skin.exists()) {
                writeSkinPack(skin, pack);
                setPack(new File(game, "options.txt"), "file/ZyntraSkin.zip", true);
            } else {
                pack.delete();
                setPack(new File(game, "options.txt"), "file/ZyntraSkin.zip", false);
            }
        } catch (Exception ignored) {
        }
        ZyntraHome.applyGamma(ctx);
    }

    /** The skin over every default player texture, old and new layouts (as skin.rs on the PC). */
    private static void writeSkinPack(File skin, File pack) throws Exception {
        pack.getParentFile().mkdirs();
        byte[] png = Files.readAllBytes(skin.toPath());
        List<String> paths = new ArrayList<>();
        paths.add("assets/minecraft/textures/entity/steve.png");
        paths.add("assets/minecraft/textures/entity/alex.png");
        for (String model : new String[]{"wide", "slim"}) {
            for (String name : new String[]{"steve", "alex", "ari", "efe", "kai", "makena", "noor", "sunny", "zuri"}) {
                paths.add("assets/minecraft/textures/entity/player/" + model + "/" + name + ".png");
            }
        }
        try (ZipOutputStream zip = new ZipOutputStream(new FileOutputStream(pack))) {
            zip.putNextEntry(new ZipEntry("pack.mcmeta"));
            zip.write("{\"pack\":{\"pack_format\":1,\"supported_formats\":[1,999],\"min_format\":1,\"max_format\":999,\"description\":\"Zyntra skin\"}}".getBytes(StandardCharsets.UTF_8));
            zip.closeEntry();
            for (String p : paths) {
                zip.putNextEntry(new ZipEntry(p));
                zip.write(png);
                zip.closeEntry();
            }
        }
    }

    /** Adds the pack to (or takes it out of) `resourcePacks` in options.txt, last = on top. */
    private static void setPack(File options, String entry, boolean on) throws Exception {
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

    @SuppressWarnings("unused")
    private static byte[] read(InputStream in) throws Exception {
        java.io.ByteArrayOutputStream out = new java.io.ByteArrayOutputStream();
        byte[] b = new byte[16384];
        int n;
        while ((n = in.read(b)) > 0) out.write(b, 0, n);
        return out.toByteArray();
    }
}
