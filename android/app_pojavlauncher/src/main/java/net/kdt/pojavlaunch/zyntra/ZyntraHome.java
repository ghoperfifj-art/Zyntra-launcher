package net.kdt.pojavlaunch.zyntra;

import android.app.AlertDialog;
import android.content.Context;
import android.content.Intent;
import android.graphics.drawable.Drawable;
import android.text.Html;
import android.view.View;
import android.view.ViewGroup;
import android.widget.ArrayAdapter;
import android.widget.Button;
import android.widget.EditText;
import android.widget.ListView;
import android.widget.SeekBar;
import android.widget.TextView;
import android.widget.Toast;

import androidx.core.content.res.ResourcesCompat;
import androidx.fragment.app.Fragment;

import net.kdt.pojavlaunch.JMinecraftVersionList;
import net.kdt.pojavlaunch.R;
import net.kdt.pojavlaunch.Tools;
import net.kdt.pojavlaunch.extra.ExtraConstants;
import net.kdt.pojavlaunch.extra.ExtraCore;
import net.kdt.pojavlaunch.prefs.LauncherPreferences;
import net.kdt.pojavlaunch.value.launcherprofiles.LauncherProfiles;
import net.kdt.pojavlaunch.value.launcherprofiles.MinecraftProfile;

import java.io.File;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.util.ArrayList;
import java.util.Iterator;
import java.util.List;
import java.util.Map;

/**
 * The home page Zyntra puts over Amethyst's, as in Zyntra for PC: one nickname (an offline
 * account), one profile whose version is picked from a list with Horizon on top, memory, gamma,
 * friends, and the pages for mods, shaders and resource packs.
 */
public final class ZyntraHome {
    private static final String NICK = "zyntra_nick";
    static final String HORIZON = "zyntra_horizon_selected";
    public static final String GAMMA = "zyntra_max_gamma";
    /** Marks Zyntra's single profile (Amethyst gives profiles random keys when it loads them). */
    private static final String PROFILE_TYPE = "zyntra";

    private ZyntraHome() {
    }

    static boolean validNick(String nick) {
        return nick != null && nick.matches("[A-Za-z0-9_]{3,16}");
    }

    public static String nick() {
        return LauncherPreferences.DEFAULT_PREF.getString(NICK, "");
    }

    static boolean horizonSelected() {
        return LauncherPreferences.DEFAULT_PREF.getBoolean(HORIZON, false);
    }

    // ---- one profile ----

    /** Zyntra's profile, made once; the others (and earlier Horizon entries) are taken out. */
    public static MinecraftProfile profile() {
        LauncherProfiles.load();
        Map<String, MinecraftProfile> all = LauncherProfiles.mainProfileJson.profiles;
        String key = null;
        String lastVersion = null;
        for (Map.Entry<String, MinecraftProfile> e : all.entrySet()) {
            if (PROFILE_TYPE.equals(e.getValue().type)) key = e.getKey();
            else if (lastVersion == null && e.getValue().lastVersionId != null && !"zyntra-horizon".equals(e.getValue().type)
                    && !"Horizon".equals(e.getValue().lastVersionId)) lastVersion = e.getValue().lastVersionId;
        }
        boolean changed = false;
        if (key == null) {
            MinecraftProfile p = new MinecraftProfile();
            p.name = "Zyntra";
            p.type = PROFILE_TYPE;
            p.icon = "default";
            p.lastVersionId = lastVersion != null ? lastVersion : "1.21.5";
            LauncherProfiles.insertMinecraftProfile(p);
            changed = true;
        }
        for (Iterator<Map.Entry<String, MinecraftProfile>> it = all.entrySet().iterator(); it.hasNext(); ) {
            if (!PROFILE_TYPE.equals(it.next().getValue().type)) {
                it.remove();
                changed = true;
            }
        }
        if (changed) LauncherProfiles.write();
        LauncherProfiles.load();
        for (Map.Entry<String, MinecraftProfile> e : LauncherProfiles.mainProfileJson.profiles.entrySet()) {
            if (PROFILE_TYPE.equals(e.getValue().type)) {
                LauncherPreferences.DEFAULT_PREF.edit().putString(LauncherPreferences.PREF_KEY_CURRENT_PROFILE, e.getKey()).apply();
                return e.getValue();
            }
        }
        throw new IllegalStateException("no Zyntra profile");
    }

    static void setVersion(String id) {
        LauncherProfiles.load();
        for (MinecraftProfile p : LauncherProfiles.mainProfileJson.profiles.values()) {
            if (PROFILE_TYPE.equals(p.type)) p.lastVersionId = id;
        }
        LauncherProfiles.write();
    }

    // ---- the version list ----

    private static final String FABRIC = "fabric:";
    private static final String FINE = "horizon:fine";

    static String horizonTitle() {
        return ZyntraFine.selected() ? "Horizon OptiFine 26.3" : "Horizon 26.3";
    }

    /** Fabric for a release: its profile json from meta.fabricmc.net, as Amethyst's installer
     *  writes it; returns the version id to launch. */
    static String installFabric(String game) throws Exception {
        net.kdt.pojavlaunch.modloaders.FabricVersion[] loaders =
                net.kdt.pojavlaunch.modloaders.FabriclikeUtils.FABRIC_UTILS.downloadLoaderVersions(game);
        if (loaders == null || loaders.length == 0) throw new Exception("Fabric нет для " + game);
        String loader = null;
        for (net.kdt.pojavlaunch.modloaders.FabricVersion l : loaders) {
            if (l.stable) {
                loader = l.version;
                break;
            }
        }
        if (loader == null) loader = loaders[0].version;
        String json = net.kdt.pojavlaunch.utils.DownloadUtils.downloadString(
                net.kdt.pojavlaunch.modloaders.FabriclikeUtils.FABRIC_UTILS.createJsonDownloadUrl(game, loader));
        String id = new org.json.JSONObject(json).getString("id");
        File dir = new File(Tools.DIR_HOME_VERSION, id);
        dir.mkdirs();
        Files.write(new File(dir, id + ".json").toPath(), json.getBytes(StandardCharsets.UTF_8));
        return id;
    }

    private static final class Entry {
        final String id, title, kind;

        Entry(String id, String title, String kind) {
            this.id = id;
            this.title = title;
            this.kind = kind;
        }
    }

    static List<Entry> versions() {
        List<Entry> list = new ArrayList<>();
        list.add(new Entry(FINE, "Horizon OptiFine 26.3", "Horizon + Zyntra Fine: графика и соединённое стекло"));
        list.add(new Entry(null, "Horizon 26.3", "Horizon · свой движок, быстрее Java"));
        List<String> installed = new ArrayList<>();
        File[] dirs = new File(Tools.DIR_HOME_VERSION).listFiles(File::isDirectory);
        if (dirs != null) for (File d : dirs) installed.add(d.getName());
        java.util.Collections.sort(installed, java.util.Collections.reverseOrder());
        for (String id : installed) list.add(new Entry(id, id, "установлена"));
        JMinecraftVersionList table = (JMinecraftVersionList) ExtraCore.getValue(ExtraConstants.RELEASE_TABLE);
        if (table != null && table.versions != null) {
            int fabric = 0;
            for (JMinecraftVersionList.Version v : table.versions) {
                if (!"release".equals(v.type) || fabric >= 12) continue;
                fabric++;
                list.add(new Entry(FABRIC + v.id, "Fabric " + v.id, "для модов и шейдеров (Iris)"));
            }
            for (JMinecraftVersionList.Version v : table.versions) {
                if ("release".equals(v.type) && !installed.contains(v.id)) list.add(new Entry(v.id, v.id, "релиз · скачается при запуске"));
            }
        }
        return list;
    }

    private static void pickVersion(Context ctx, View home) {
        List<Entry> list = versions();
        ArrayAdapter<Entry> adapter = new ArrayAdapter<Entry>(ctx, 0, list) {
            @Override
            public View getView(int i, View v, ViewGroup parent) {
                TextView t = v instanceof TextView ? (TextView) v : new TextView(ctx);
                Entry e = list.get(i);
                int pad = dp(ctx, 14);
                t.setPadding(pad, pad, pad, pad);
                t.setTextColor(ctx.getResources().getColor(R.color.primary_text));
                t.setTextSize(15);
                boolean selected = e.id == null ? horizonSelected() && !ZyntraFine.selected()
                        : FINE.equals(e.id) ? horizonSelected() && ZyntraFine.selected()
                        : !horizonSelected() && e.id.equals(currentVersion());
                t.setText(Html.fromHtml("<b>" + Html.escapeHtml(e.title) + "</b><br><small><font color='#948AA0'>"
                        + Html.escapeHtml(e.kind) + "</font></small>"));
                t.setBackgroundResource(selected ? R.drawable.zyntra_nav_selected : R.drawable.zyntra_menu_item);
                Drawable block = ResourcesCompat.getDrawable(ctx.getResources(), R.drawable.ic_pojav_full, null);
                if (block != null) {
                    block.setBounds(0, 0, dp(ctx, 32), dp(ctx, 32));
                    t.setCompoundDrawablesRelative(block, null, null, null);
                    t.setCompoundDrawablePadding(dp(ctx, 14));
                }
                return t;
            }
        };
        ListView lv = new ListView(ctx);
        lv.setDivider(null);
        lv.setPadding(dp(ctx, 8), dp(ctx, 8), dp(ctx, 8), dp(ctx, 8));
        lv.setBackgroundColor(ctx.getResources().getColor(R.color.background_app));
        lv.setAdapter(adapter);
        AlertDialog dialog = new AlertDialog.Builder(ctx).setTitle("Версия").setView(lv).create();
        lv.setOnItemClickListener((parent, view, pos, id) -> {
            Entry e = list.get(pos);
            boolean horizon = e.id == null || FINE.equals(e.id);
            LauncherPreferences.DEFAULT_PREF.edit().putBoolean(HORIZON, horizon)
                    .putBoolean(ZyntraFine.SELECTED, FINE.equals(e.id)).apply();
            dialog.dismiss();
            if (horizon) {
                showVersion(ctx, home);
                updatePresence(ctx);
                return;
            }
            if (e.id != null && e.id.startsWith(FABRIC)) {
                Toast.makeText(ctx, "Ставлю Fabric для " + e.id.substring(FABRIC.length()) + "…", Toast.LENGTH_SHORT).show();
                android.os.Handler main = new android.os.Handler(android.os.Looper.getMainLooper());
                new Thread(() -> {
                    try {
                        String fabricId = installFabric(e.id.substring(FABRIC.length()));
                        setVersion(fabricId);
                        main.post(() -> {
                            showVersion(ctx, home);
                            updatePresence(ctx);
                        });
                    } catch (Exception ex) {
                        main.post(() -> Toast.makeText(ctx, "Fabric не установлен: " + ex.getMessage(), Toast.LENGTH_LONG).show());
                    }
                }).start();
                return;
            }
            if (e.id != null) setVersion(e.id);
            showVersion(ctx, home);
            updatePresence(ctx);
        });
        dialog.show();
    }

    static String currentVersion() {
        try {
            return profile().lastVersionId;
        } catch (Exception e) {
            return "";
        }
    }

    private static void showVersion(Context ctx, View home) {
        TextView v = home.findViewById(R.id.zyntra_version);
        String title = horizonSelected() ? horizonTitle() : currentVersion();
        v.setText(Html.fromHtml("<b>" + Html.escapeHtml(title) + "</b>"));
        Drawable block = ResourcesCompat.getDrawable(ctx.getResources(), R.drawable.ic_pojav_full, null);
        Drawable arrow = ResourcesCompat.getDrawable(ctx.getResources(), R.drawable.spinner_arrow, null);
        if (block != null) block.setBounds(0, 0, dp(ctx, 36), dp(ctx, 36));
        if (arrow != null) arrow.setBounds(0, 0, dp(ctx, 18), dp(ctx, 18));
        v.setCompoundDrawablesRelative(block, null, arrow, null);
    }

    static int dp(Context ctx, int v) {
        return Math.round(v * ctx.getResources().getDisplayMetrics().density);
    }

    // ---- gamma ----

    /** «Яркость на максимум»: gamma 1000000 in options.txt, so dark places are bright. Minecraft
     *  1.19 and newer only accept up to 1.0 and reset bigger values; off gives back 0.5. */
    static void applyGamma(Context ctx) {
        try {
            File options = new File(Tools.getGameDirPath(profile()), "options.txt");
            String value = LauncherPreferences.DEFAULT_PREF.getBoolean(GAMMA, false) ? "1000000.0" : "0.5";
            List<String> lines = options.exists() ? new ArrayList<>(Files.readAllLines(options.toPath(), StandardCharsets.UTF_8)) : new ArrayList<>();
            boolean found = false;
            for (int i = 0; i < lines.size(); i++) {
                if (lines.get(i).startsWith("gamma:")) {
                    lines.set(i, "gamma:" + value);
                    found = true;
                }
            }
            if (!found) lines.add("gamma:" + value);
            options.getParentFile().mkdirs();
            Files.write(options.toPath(), lines, StandardCharsets.UTF_8);
        } catch (Exception ignored) {
        }
    }

    // ---- the page ----

    public static void bind(Fragment fragment, View view, Button play) {
        Context ctx = fragment.requireContext();
        try {
            profile();
        } catch (Exception ignored) {
        }

        int icon = dp(ctx, 26);
        for (int id : new int[]{R.id.zyntra_mods, R.id.zyntra_shaders, R.id.zyntra_skins, R.id.zyntra_packs}) {
            TextView t = view.findViewById(id);
            Drawable d = t.getCompoundDrawablesRelative()[0];
            if (d != null) {
                d.setBounds(0, 0, icon, icon);
                t.setCompoundDrawablesRelative(d, null, null, null);
            }
        }

        EditText nick = view.findViewById(R.id.zyntra_nick);
        nick.setText(nick());
        nick.setOnEditorActionListener((v, id, e) -> {
            saveNick(ctx, view, nick.getText().toString().trim());
            v.clearFocus();
            return false;
        });
        nick.setOnFocusChangeListener((v, focus) -> {
            if (!focus) saveNick(ctx, view, nick.getText().toString().trim());
        });

        SeekBar ram = view.findViewById(R.id.zyntra_ram);
        TextView ramLabel = view.findViewById(R.id.zyntra_ram_label);
        int total = Math.max(2048, Tools.getTotalDeviceMemory(ctx));
        int max = Math.max(1024, total - 1024);
        ram.setMax((max - 1024) / 256);
        ram.setProgress(Math.max(0, (LauncherPreferences.PREF_RAM_ALLOCATION - 1024) / 256));
        Runnable label = () -> ramLabel.setText(String.format(java.util.Locale.ROOT, "Память: %.1f ГБ из %.1f ГБ",
                (1024 + ram.getProgress() * 256) / 1024f, total / 1024f));
        label.run();
        ram.setOnSeekBarChangeListener(new SeekBar.OnSeekBarChangeListener() {
            @Override
            public void onProgressChanged(SeekBar s, int p, boolean user) {
                label.run();
            }

            @Override
            public void onStartTrackingTouch(SeekBar s) {
            }

            @Override
            public void onStopTrackingTouch(SeekBar s) {
                int mb = 1024 + s.getProgress() * 256;
                LauncherPreferences.PREF_RAM_ALLOCATION = mb;
                LauncherPreferences.DEFAULT_PREF.edit().putInt("allocation", mb).apply();
            }
        });

        // Версия: the list, from the row or the pencil.
        View.OnClickListener pick = v -> pickVersion(ctx, view);
        view.findViewById(R.id.zyntra_version).setOnClickListener(pick);
        view.findViewById(R.id.edit_profile_button).setOnClickListener(pick);

        play.setOnClickListener(v -> {
            String n = nick.getText().toString().trim();
            if (!validNick(n)) {
                Toast.makeText(ctx, "Введи ник: 3–16 латинских букв, цифр или _", Toast.LENGTH_LONG).show();
                nick.requestFocus();
                return;
            }
            saveNick(ctx, view, n);
            if (horizonSelected()) {
                ZyntraGame.startHorizon(ctx, null);
                return;
            }
            ZyntraGame.prepareJava(ctx);
            ExtraCore.setValue(ExtraConstants.LAUNCH_GAME, true);
        });

        View.OnClickListener friends = v -> ctx.startActivity(new Intent(ctx, FriendsActivity.class));
        view.findViewById(R.id.zyntra_friends_card).setOnClickListener(friends);
        view.findViewById(R.id.zyntra_nav_friends).setOnClickListener(friends);
        View.OnClickListener settings = v -> ctx.startActivity(new Intent(ctx, ZyntraSettingsActivity.class));
        view.findViewById(R.id.zyntra_settings).setOnClickListener(settings);
        view.findViewById(R.id.zyntra_nav_settings).setOnClickListener(settings);
        View.OnClickListener mods = v -> ModsActivity.open(ctx, "mod");
        view.findViewById(R.id.zyntra_mods).setOnClickListener(mods);
        view.findViewById(R.id.zyntra_nav_mods).setOnClickListener(mods);
        view.findViewById(R.id.zyntra_shaders).setOnClickListener(v -> ModsActivity.open(ctx, "shader"));
        view.findViewById(R.id.zyntra_packs).setOnClickListener(v -> ModsActivity.open(ctx, "resourcepack"));
        view.findViewById(R.id.zyntra_skins).setOnClickListener(v -> ctx.startActivity(new Intent(ctx, SkinsActivity.class)));
        for (int id : new int[]{R.id.zyntra_nav_home, R.id.zyntra_nav_friends, R.id.zyntra_nav_mods, R.id.zyntra_nav_settings}) {
            TextView t = view.findViewById(id);
            Drawable d = t.getCompoundDrawables()[1];
            if (d != null) {
                d.setBounds(0, 0, dp(ctx, 22), dp(ctx, 22));
                t.setCompoundDrawables(null, d, null, null);
            }
        }

        FriendsHub.get(ctx).start();
        resume(fragment, view);
    }

    private static void saveNick(Context ctx, View view, String n) {
        if (!validNick(n)) {
            if (!n.isEmpty()) Toast.makeText(ctx, "Ник: 3–16 латинских букв, цифр или _", Toast.LENGTH_SHORT).show();
            return;
        }
        LauncherPreferences.DEFAULT_PREF.edit().putString(NICK, n).apply();
        ExtraCore.setValue(ExtraConstants.MOJANG_LOGIN_TODO, new String[]{n, ""});
        welcome(view);
        updatePresence(ctx);
    }

    private static void welcome(View view) {
        if (view == null) return;
        TextView w = view.findViewById(R.id.zyntra_welcome);
        String n = nick();
        w.setText(Html.fromHtml(n.isEmpty() ? "Добро пожаловать!"
                : "Добро пожаловать, <font color='#DEA8EE'>" + Html.escapeHtml(n) + "</font>"));
    }

    static void updatePresence(Context ctx) {
        if (horizonSelected()) FriendsHub.get(ctx).setMe(nick(), horizonTitle(), "");
        else {
            String v = currentVersion();
            FriendsHub.get(ctx).setMe(nick(), v, v);
        }
    }

    public static void resume(Fragment fragment, View view) {
        if (view == null || fragment.getContext() == null) return;
        Context ctx = fragment.requireContext();
        welcome(view);
        showVersion(ctx, view);
        updatePresence(ctx);
        FriendsHub hub = FriendsHub.get(ctx);
        TextView summary = view.findViewById(R.id.zyntra_friends_summary);
        int total = hub.friends().size(), online = 0;
        for (FriendsHub.Friend f : hub.friends()) {
            FriendsHub.Status s = hub.status(f.code);
            if (s != null && s.online) online++;
        }
        summary.setText(total == 0 ? "Добавить друга →" : "В сети: " + online + " из " + total + "  ·  открыть →");
    }
}
