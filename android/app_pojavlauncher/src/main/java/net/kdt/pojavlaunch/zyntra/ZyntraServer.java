package net.kdt.pojavlaunch.zyntra;

import android.app.Activity;
import android.content.Context;
import android.content.Intent;
import android.os.Build;

import net.kdt.pojavlaunch.JMinecraftVersionList;
import net.kdt.pojavlaunch.NewJREUtil;
import net.kdt.pojavlaunch.Tools;
import net.kdt.pojavlaunch.multirt.MultiRTUtils;
import net.kdt.pojavlaunch.prefs.LauncherPreferences;

import org.json.JSONArray;
import org.json.JSONObject;

import java.io.File;
import java.io.FileOutputStream;
import java.io.InputStream;
import java.net.HttpURLConnection;
import java.net.InetSocketAddress;
import java.net.Socket;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.security.SecureRandom;
import java.util.ArrayList;
import java.util.List;
import java.util.UUID;

/**
 * The friends' server from the phone, as «Мой сервер» in Zyntra for PC (src/friends.rs): Mojang's
 * server.jar of the chosen version, only the friends on its whitelist, opened to the internet by
 * the built-in tunnel; the address and who plays reach the friends in the status.
 */
public final class ZyntraServer {
    public static final int PORT = 25590, RCON = 25591;
    public enum State {OFF, STARTING, ON, FAILED}

    private static volatile State sState = State.OFF;
    private static volatile String sMessage = "";
    private static BoreTunnel sTunnel;
    private static File sDir;
    private static String sPassword;
    private static volatile String sVersion = "";
    private static volatile boolean sHorizon;
    /** The content mods the open server plays with, for guests. */
    private static volatile JSONArray sMods = new JSONArray();

    static String command(String cmd) {
        if (!sHorizon) return Rcon.run(RCON, sPassword, cmd);
        try (Socket s = new Socket()) {
            s.connect(new InetSocketAddress("127.0.0.1", ServerService.CONSOLE), 2000);
            s.setSoTimeout(5000);
            s.getOutputStream().write((sPassword + " " + cmd + "\n").getBytes(StandardCharsets.UTF_8));
            return new java.io.BufferedReader(new java.io.InputStreamReader(s.getInputStream(), StandardCharsets.UTF_8)).readLine();
        } catch (Exception e) {
            return null;
        }
    }

    /** The Minecraft version of the open server: what guests need. */
    public static String version() {
        return sVersion;
    }

    private ZyntraServer() {
    }

    public static State state() {
        return sState;
    }

    public static String message() {
        return sMessage;
    }

    private static void stage(Runnable ui, State s, String m) {
        sState = s;
        sMessage = m;
        if (ui != null) ui.run();
    }

    /** The version the server runs: the chosen Java version, Fabric's own one under it. */
    static String baseVersion() throws Exception {
        String id = ZyntraHome.currentVersion();
        File json = new File(Tools.DIR_HOME_VERSION, id + "/" + id + ".json");
        if (!json.exists()) throw new Exception("Сначала один раз запусти версию " + id + " кнопкой «Играть»");
        JSONObject v = new JSONObject(new String(Files.readAllBytes(json.toPath()), StandardCharsets.UTF_8));
        return v.optString("inheritsFrom", id).isEmpty() ? id : v.optString("inheritsFrom", id);
    }

    private static JSONObject versionJson(String id) throws Exception {
        File json = new File(Tools.DIR_HOME_VERSION, id + "/" + id + ".json");
        if (!json.exists()) throw new Exception("Сначала один раз запусти версию " + id + " кнопкой «Играть»");
        return new JSONObject(new String(Files.readAllBytes(json.toPath()), StandardCharsets.UTF_8));
    }

    /** Opens the server; blocks (run it off the main thread). `ui` runs on each change. */
    public static void open(Activity activity, String world, boolean creative, int maxPlayers, Runnable ui) {
        if (sState == State.STARTING || sState == State.ON) return;
        try {
            String nick = ZyntraHome.nick();
            if (!ZyntraHome.validNick(nick)) throw new Exception("Сначала введи ник на главной");
            stage(ui, State.STARTING, "Подготовка сервера");
            sHorizon = ZyntraHome.horizonSelected();
            if (sHorizon) {
                openHorizon(activity, nick, world, creative, maxPlayers, ui);
                return;
            }
            String id = baseVersion();
            sVersion = id;
            JSONObject json = versionJson(id);
            File dir = new File(activity.getFilesDir(), "servers/" + id);
            dir.mkdirs();
            sDir = dir;

            // Java for this version: the launcher's own, downloaded if it isn't here yet.
            stage(ui, State.STARTING, "Сервер: Java");
            JMinecraftVersionList.Version info = Tools.getVersionInfo(id);
            NewJREUtil.installNewJreIfNeeded(activity, info);
            int major = json.optJSONObject("javaVersion") == null ? 8 : json.getJSONObject("javaVersion").optInt("majorVersion", 8);
            String runtime = MultiRTUtils.getNearestJreName(major);
            if (runtime == null) throw new Exception("Нет Java " + major + " для сервера: запусти версию " + id + " один раз");

            File jar = new File(dir, "server.jar");
            if (!jar.exists()) {
                stage(ui, State.STARTING, "Сервер: загрузка server.jar");
                JSONObject server = json.getJSONObject("downloads").optJSONObject("server");
                if (server == null) throw new Exception("У версии " + id + " нет сервера от Mojang");
                download(server.getString("url"), jar);
            }

            stage(ui, State.STARTING, "Сервер: настройка");
            Files.write(new File(dir, "eula.txt").toPath(), "eula=true\n".getBytes(StandardCharsets.UTF_8));
            sPassword = LauncherPreferences.DEFAULT_PREF.getString("zyntra_rcon", null);
            if (sPassword == null) {
                byte[] r = new byte[18];
                new SecureRandom().nextBytes(r);
                sPassword = android.util.Base64.encodeToString(r, android.util.Base64.NO_WRAP | android.util.Base64.URL_SAFE);
                LauncherPreferences.DEFAULT_PREF.edit().putString("zyntra_rcon", sPassword).apply();
            }
            String level = world == null || world.trim().isEmpty() ? "Мир друзей" : world.trim().replaceAll("[\\\\/:*?\"<>|]", "");
            java.util.Map<String, String> props = new java.util.HashMap<>();
            props.put("online-mode", "false");
            props.put("white-list", "true");
            props.put("enforce-whitelist", "true");
            props.put("server-ip", vpnAddress() != null ? "" : "127.0.0.1"); // also Stealth VPN's address (whitelist decides)
            props.put("server-port", String.valueOf(PORT));
            props.put("max-players", String.valueOf(maxPlayers));
            props.put("level-name", level);
            props.put("gamemode", creative ? "creative" : "survival");
            props.put("view-distance", "6");
            props.put("simulation-distance", "5");
            props.put("sync-chunk-writes", "false");
            props.put("enable-rcon", "true");
            props.put("rcon.port", String.valueOf(RCON));
            props.put("rcon.password", sPassword);
            props.put("broadcast-rcon-to-ops", "false");
            props.put("motd", "Zyntra: " + nick);
            setProperties(new File(dir, "server.properties"), props);
            writeWhitelist(dir, allowed(activity));
            writeOps(dir, ops(activity, allowed(activity)));
            bringWorld(activity, dir, level);

            stage(ui, State.STARTING, "Сервер: запуск");
            Intent i = new Intent(activity, ServerService.class)
                    .putExtra(ServerService.DIR, dir.getAbsolutePath())
                    .putExtra(ServerService.RUNTIME, runtime)
                    .putExtra(ServerService.RAM, Math.max(1024, Math.min(2048, LauncherPreferences.PREF_RAM_ALLOCATION / 2)));
            if (Build.VERSION.SDK_INT >= 26) activity.startForegroundService(i);
            else activity.startService(i);
            long started = System.currentTimeMillis();
            while (!listening(PORT)) {
                if (System.currentTimeMillis() - started > 240_000) throw new Exception("Сервер не запустился: смотри " + new File(dir, "logs/latest.log"));
                File err = new File(dir, "zyntra-error.txt");
                if (err.exists()) throw new Exception("Java не запустилась: " + new String(Files.readAllBytes(err.toPath())));
                Thread.sleep(1000);
            }

            stage(ui, State.STARTING, "Сервер: открываю доступ для друзей");
            openAccess(activity, level, maxPlayers, ui);
            watch(activity, level, maxPlayers, ui);
        } catch (Exception e) {
            stop(activity);
            stage(ui, State.FAILED, e.getMessage());
        }
    }

    /** Horizon's server: the engine on the files Horizon prepared on this phone, in its own folder. */
    private static void openHorizon(Activity activity, String nick, String world, boolean creative, int maxPlayers, Runnable ui) throws Exception {
        File resources = new File(activity.getFilesDir(), "resources");
        if (!new File(resources, "assets").isDirectory())
            throw new Exception("Сначала один раз запусти Horizon: он скачает и подготовит файлы игры");
        sVersion = "26.3";
        File dir = new File(activity.getFilesDir(), "horizon-server");
        dir.mkdirs();
        sDir = dir;
        byte[] r = new byte[18];
        new SecureRandom().nextBytes(r);
        sPassword = android.util.Base64.encodeToString(r, android.util.Base64.NO_WRAP | android.util.Base64.URL_SAFE);
        String level = world == null || world.trim().isEmpty() ? "Мир друзей" : world.trim().replaceAll("[\\\\/:*?\"<>|]", "");
        java.util.Map<String, String> props = new java.util.HashMap<>();
        props.put("online-mode", "false");
        props.put("white-list", "true");
        props.put("enforce-whitelist", "true");
        props.put("server-ip", vpnAddress() != null ? "" : "127.0.0.1"); // also Stealth VPN's address (whitelist decides)
        props.put("server-port", String.valueOf(PORT));
        props.put("max-players", String.valueOf(maxPlayers));
        props.put("level-name", level);
        props.put("gamemode", creative ? "creative" : "survival");
        props.put("view-distance", "6");
        props.put("simulation-distance", "5");
        props.put("motd", "Zyntra Horizon: " + nick);
        setProperties(new File(dir, "server.properties"), props);
        Files.write(new File(dir, "eula.txt").toPath(), "eula=true\n".getBytes(StandardCharsets.UTF_8));
        writeWhitelist(dir, allowed(activity));
        writeOps(dir, ops(activity, allowed(activity)));
        new File(dir, "zyntra-error.txt").delete();
        new File(dir, "console.log").delete();
        bringWorld(activity, dir, level);
        sMods = ZyntraBeasts.forServer(activity, dir, new File(dir, level));

        stage(ui, State.STARTING, "Сервер Horizon: запуск");
        Intent i = new Intent(activity, ServerService.class)
                .putExtra(ServerService.DIR, dir.getAbsolutePath())
                .putExtra(ServerService.HORIZON, true)
                .putExtra(ServerService.RESOURCES, resources.getAbsolutePath())
                .putExtra(ServerService.TOKEN, sPassword);
        if (Build.VERSION.SDK_INT >= 26) activity.startForegroundService(i);
        else activity.startService(i);
        long started = System.currentTimeMillis();
        while (!listening(PORT)) {
            if (System.currentTimeMillis() - started > 240_000) throw new Exception("Сервер Horizon не запустился: смотри " + new File(dir, "console.log"));
            File err = new File(dir, "zyntra-error.txt");
            if (err.exists()) throw new Exception("Сервер Horizon не запустился: " + new String(Files.readAllBytes(err.toPath())));
            File console = new File(dir, "console.log");
            if (console.exists()) {
                for (String line : Files.readAllLines(console.toPath(), StandardCharsets.UTF_8)) {
                    if (line.contains("panicked at") || line.contains("allocation") && line.contains("failed"))
                        throw new Exception("Сервер Horizon упал: " + line);
                }
            }
            Thread.sleep(1000);
        }
        if (sMods.length() > 0) ZyntraBeasts.keep(new File(dir, level));
        stage(ui, State.STARTING, "Сервер: открываю доступ для друзей");
        openAccess(activity, level, maxPlayers, ui);
        watch(activity, level, maxPlayers, ui);
    }

    /** The tunnel for friends anywhere; friends on Stealth VPN also get in by its address, and
     *  only by it when bore.pub can't be reached (as friends.rs on the PC). */
    private static void openAccess(Activity activity, String level, int maxPlayers, Runnable ui) throws Exception {
        try {
            sTunnel = BoreTunnel.open(PORT, new BoreTunnel.Listener() {
                @Override
                public void moved(String address) {
                    FriendsHub.get(activity).setHosting(address, level, null, maxPlayers, allowed(activity));
                }

                @Override
                public void closed(String reason) {
                    sTunnel = null;
                    String direct = directAddress();
                    if (direct != null) {
                        FriendsHub.get(activity).setHosting(direct, level, null, maxPlayers, allowed(activity));
                        stage(ui, State.ON, direct + " (только Stealth VPN)");
                        return;
                    }
                    stop(activity);
                    stage(ui, State.FAILED, "Связь пропала: включи VPN и открой сервер снова");
                }
            });
        } catch (Exception e) {
            if (directAddress() == null) throw e;
            sTunnel = null;
        }
        String address = hostAddress();
        FriendsHub.get(activity).setHosting(address, level, new JSONArray(), maxPlayers, allowed(activity));
        stage(ui, State.ON, sTunnel != null ? address : address + " (только Stealth VPN)");
    }

    /** Where friends join: the tunnel, or the VPN address without one. */
    static String hostAddress() {
        BoreTunnel tunnel = sTunnel;
        return tunnel != null ? tunnel.address() : directAddress();
    }

    /** This phone's address inside Stealth VPN (10.8.x.x), which its server gives each client and
     *  forwards between them; null off the VPN. Nothing is sent. */
    static String vpnAddress() {
        try (java.net.DatagramSocket socket = new java.net.DatagramSocket()) {
            socket.connect(java.net.InetAddress.getByName("10.8.1.1"), 9);
            String ip = socket.getLocalAddress().getHostAddress();
            return ip != null && ip.startsWith("10.8.") ? ip : null;
        } catch (Exception e) {
            return null;
        }
    }

    /** The server's VPN address while it is open, for friends on the same VPN server. */
    static String directAddress() {
        String ip = vpnAddress();
        return ip == null || sState == State.OFF ? null : ip + ":" + PORT;
    }

    public static boolean horizon() {
        return sHorizon;
    }

    static JSONArray mods() {
        return sHorizon ? sMods : new JSONArray();
    }

    private static volatile File sWorldOnServer, sWorldInSaves;

    /** Where single-player worlds are: Horizon's own folder, or the Java game folder. */
    static File saves(Context ctx) throws Exception {
        return ZyntraHome.horizonSelected() ? new File(ctx.getFilesDir(), "saves")
                : new File(Tools.getGameDirPath(ZyntraHome.profile()), "saves");
    }

    static File serverDir(Context ctx) throws Exception {
        return ZyntraHome.horizonSelected() ? new File(ctx.getFilesDir(), "horizon-server")
                : new File(ctx.getFilesDir(), "servers/" + baseVersion());
    }

    /** Worlds that can be opened: the server's own and the single-player ones, by name. */
    public static List<String> worlds(Context ctx) {
        java.util.TreeSet<String> names = new java.util.TreeSet<>();
        try {
            for (File dir : new File[]{serverDir(ctx), saves(ctx)}) {
                File[] list = dir.listFiles(f -> new File(f, "level.dat").exists());
                if (list != null) for (File f : list) names.add(f.getName());
            }
        } catch (Exception ignored) {
        }
        return new ArrayList<>(names);
    }

    private static long saved(File world) {
        return new File(world, "level.dat").lastModified();
    }

    /** The newer copy of the world wins: a single-player one replaces the server's. */
    private static void bringWorld(Context ctx, File serverDir, String level) throws Exception {
        File inSaves = new File(saves(ctx), level), onServer = new File(serverDir, level);
        sWorldOnServer = onServer;
        sWorldInSaves = inSaves;
        if (new File(inSaves, "level.dat").exists() && saved(inSaves) > saved(onServer)) {
            deleteTree(onServer);
            copyTree(inSaves, onServer);
        }
    }

    /** After the server saved and stopped: the world back to single-player (through a copy). */
    private static void giveBack() {
        File onServer = sWorldOnServer, inSaves = sWorldInSaves;
        if (onServer == null || inSaves == null || !new File(onServer, "level.dat").exists()) return;
        try {
            File temp = new File(inSaves.getParentFile(), "." + inSaves.getName() + ".zyntra");
            deleteTree(temp);
            copyTree(onServer, temp);
            deleteTree(inSaves);
            if (!temp.renameTo(inSaves)) copyTree(temp, inSaves);
        } catch (Exception ignored) {
        }
    }

    private static void copyTree(File from, File to) throws Exception {
        if (from.isDirectory()) {
            to.mkdirs();
            File[] list = from.listFiles();
            if (list != null) for (File f : list) if (!f.getName().equals("session.lock")) copyTree(f, new File(to, f.getName()));
        } else {
            Files.copy(from.toPath(), to.toPath(), java.nio.file.StandardCopyOption.REPLACE_EXISTING);
        }
    }

    private static void deleteTree(File f) {
        File[] list = f.listFiles();
        if (list != null) for (File c : list) deleteTree(c);
        f.delete();
    }

    /** While open: the whitelist follows the friends list, who plays goes into the status. */
    private static void watch(Context ctx, String level, int max, Runnable ui) {
        new Thread(() -> {
            List<String> applied = allowed(ctx);
            int down = 0;
            while (sState == State.ON) {
                try {
                    Thread.sleep(10000);
                } catch (InterruptedException ignored) {
                }
                if (sState != State.ON) return;
                down = listening(PORT) ? 0 : down + 1;
                if (down >= 3) {
                    stop(ctx);
                    stage(ui, State.FAILED, "Сервер остановился: смотри logs в папке сервера");
                    return;
                }
                List<String> now = allowed(ctx);
                if (!now.equals(applied)) {
                    try {
                        writeWhitelist(sDir, now);
                        command("whitelist reload");
                        // New operators get it by command too: server.jar reads ops.json only on start.
                        List<String> before = ops(ctx, applied);
                        List<String> after = ops(ctx, now);
                        writeOps(sDir, after);
                        for (String n : after) if (!before.contains(n)) command("op " + n);
                        applied = now;
                    } catch (Exception ignored) {
                    }
                }
                String list = command("list");
                JSONArray players = new JSONArray();
                if (list != null && list.contains(":")) {
                    for (String n : list.substring(list.indexOf(':') + 1).split(",")) if (!n.trim().isEmpty()) players.put(n.trim());
                }
                String address = hostAddress();
                if (address != null) FriendsHub.get(ctx).setHosting(address, level, players, max, now);
                if (ui != null) ui.run();
            }
        }, "ZyntraServerWatch").start();
    }

    public static void stop(Context ctx) {
        State was = sState;
        sState = State.OFF;
        sMessage = "";
        if (sTunnel != null) sTunnel.close();
        sTunnel = null;
        FriendsHub.get(ctx).setHosting(null, null, null, 0, null);
        if (was == State.ON || was == State.STARTING) {
            if (sPassword != null) command("stop");
            long asked = System.currentTimeMillis();
            while (listening(PORT) && System.currentTimeMillis() - asked < 30_000) {
                try {
                    Thread.sleep(500);
                } catch (InterruptedException ignored) {
                }
            }
            giveBack();
        }
    }

    /** This player and the friends whose names are known. */
    static List<String> allowed(Context ctx) {
        List<String> names = new ArrayList<>();
        names.add(ZyntraHome.nick());
        for (FriendsHub.Friend f : FriendsHub.get(ctx).friends()) if (f.name != null && !f.name.isEmpty() && !names.contains(f.name)) names.add(f.name);
        java.util.Collections.sort(names);
        return names;
    }

    /** Who is an operator: the owner, and everyone or the picked friends (the server card's choice). */
    static List<String> ops(Context ctx, List<String> allowed) {
        android.content.SharedPreferences prefs = net.kdt.pojavlaunch.prefs.LauncherPreferences.DEFAULT_PREF;
        String choice = prefs.getString("zyntra_server_ops", "me");
        java.util.Set<String> picked = prefs.getStringSet("zyntra_server_op_friends", java.util.Collections.emptySet());
        List<String> names = new ArrayList<>();
        for (String n : allowed)
            if (n.equals(ZyntraHome.nick()) || choice.equals("all") || (choice.equals("picked") && picked.contains(n))) names.add(n);
        return names;
    }

    /** ops.json by hand, for the same reason as the whitelist. */
    private static void writeOps(File dir, List<String> names) throws Exception {
        JSONArray list = new JSONArray();
        for (String n : names) {
            UUID id = UUID.nameUUIDFromBytes(("OfflinePlayer:" + n).getBytes(StandardCharsets.UTF_8));
            list.put(new JSONObject().put("uuid", id.toString()).put("name", n).put("level", 4).put("bypassesPlayerLimit", false));
        }
        Files.write(new File(dir, "ops.json").toPath(), list.toString(2).getBytes(StandardCharsets.UTF_8));
    }

    /** Written by hand, case kept: an offline server's id of a name (as friends.rs does). */
    private static void writeWhitelist(File dir, List<String> names) throws Exception {
        JSONArray list = new JSONArray();
        for (String n : names) {
            UUID id = UUID.nameUUIDFromBytes(("OfflinePlayer:" + n).getBytes(StandardCharsets.UTF_8));
            list.put(new JSONObject().put("uuid", id.toString()).put("name", n));
        }
        Files.write(new File(dir, "whitelist.json").toPath(), list.toString(2).getBytes(StandardCharsets.UTF_8));
    }

    private static void setProperties(File file, java.util.Map<String, String> props) throws Exception {
        List<String> lines = file.exists() ? new ArrayList<>(Files.readAllLines(file.toPath(), StandardCharsets.UTF_8)) : new ArrayList<>();
        java.util.Map<String, String> left = new java.util.HashMap<>(props);
        for (int i = 0; i < lines.size(); i++) {
            int eq = lines.get(i).indexOf('=');
            if (eq <= 0 || lines.get(i).startsWith("#")) continue;
            String k = lines.get(i).substring(0, eq);
            if (left.containsKey(k)) lines.set(i, k + "=" + left.remove(k));
        }
        for (java.util.Map.Entry<String, String> e : left.entrySet()) lines.add(e.getKey() + "=" + e.getValue());
        Files.write(file.toPath(), lines, StandardCharsets.UTF_8);
    }

    static boolean listening(int port) {
        try (Socket s = new Socket()) {
            s.connect(new InetSocketAddress("127.0.0.1", port), 1500);
            return true;
        } catch (Exception e) {
            return false;
        }
    }

    private static void download(String url, File to) throws Exception {
        File part = new File(to.getPath() + ".part");
        HttpURLConnection c = (HttpURLConnection) new URL(url).openConnection();
        try (InputStream in = c.getInputStream(); FileOutputStream out = new FileOutputStream(part)) {
            byte[] buf = new byte[65536];
            int n;
            while ((n = in.read(buf)) > 0) out.write(buf, 0, n);
        } finally {
            c.disconnect();
        }
        if (!part.renameTo(to)) throw new Exception("не удалось сохранить server.jar");
    }
}
