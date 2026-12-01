package net.kdt.pojavlaunch.zyntra;

import android.app.Activity;
import android.content.Context;
import android.content.Intent;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.text.Html;
import android.view.inputmethod.EditorInfo;
import android.widget.EditText;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;
import android.widget.Toast;

import androidx.core.content.res.ResourcesCompat;

import net.kdt.pojavlaunch.R;
import net.kdt.pojavlaunch.Tools;

import org.json.JSONArray;
import org.json.JSONObject;

import java.io.File;
import java.io.FileOutputStream;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.net.URLEncoder;
import java.nio.charset.StandardCharsets;

/** «Моды», «Шейдеры», «Ресурспаки» from Modrinth, as the PC pages: search for the chosen version
 *  and install into the game folder in one tap. */
public class ModsActivity extends Activity {
    private static final String API = "https://api.modrinth.com/v2";
    private final Handler mMain = new Handler(Looper.getMainLooper());
    private String mType;
    private String mVersion;
    /** Horizon chosen: its mods come from Horizon's own registry, everything goes to its folder. */
    private boolean mHorizon;
    private static final String HORIZON_INDEX = "https://horizon-rust.github.io/horizon-mods/index.json";
    private LinearLayout mList;
    private TextView mStatus;

    public static void open(Context ctx, String type) {
        ctx.startActivity(new Intent(ctx, ModsActivity.class).putExtra("type", type));
    }

    private int dp(int v) {
        return ZyntraHome.dp(this, v);
    }

    private String title() {
        return "shader".equals(mType) ? "Шейдеры" : "resourcepack".equals(mType) ? "Ресурспаки" : "Моды";
    }

    private String folder() {
        return "shader".equals(mType) ? "shaderpacks" : "resourcepack".equals(mType) ? "resourcepacks" : "mods";
    }

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        mType = getIntent().getStringExtra("type");
        mHorizon = ZyntraHome.horizonSelected();
        mVersion = mHorizon ? "26.3" : ZyntraHome.currentVersion();

        ScrollView scroll = new ScrollView(this);
        scroll.setBackgroundColor(getResources().getColor(R.color.background_app));
        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setPadding(dp(16), dp(16), dp(16), dp(24));
        scroll.addView(root);

        TextView title = new TextView(this);
        title.setText(title());
        title.setTextSize(22);
        title.setTextColor(getResources().getColor(R.color.primary_text));
        title.setTypeface(ResourcesCompat.getFont(this, R.font.noto_sans_bold));
        root.addView(title);
        TextView sub = new TextView(this);
        sub.setText(mHorizon ? ("mod".equals(mType) ? "Каталог модов Horizon" : "Modrinth · для Horizon 26.3")
                : "Modrinth · для версии " + mVersion + ("mod".equals(mType) ? " · моды Fabric" : "shader".equals(mType) ? " · нужен Iris (мод Fabric)" : ""));
        sub.setTextColor(getResources().getColor(R.color.secondary_text));
        sub.setPadding(0, dp(2), 0, dp(10));
        root.addView(sub);

        EditText search = new EditText(this);
        search.setHint("Поиск");
        search.setSingleLine(true);
        search.setImeOptions(EditorInfo.IME_ACTION_SEARCH);
        search.setTextColor(getResources().getColor(R.color.primary_text));
        search.setHintTextColor(getResources().getColor(R.color.secondary_text));
        search.setBackgroundResource(R.drawable.zyntra_field);
        search.setPadding(dp(12), 0, dp(12), 0);
        root.addView(search, new LinearLayout.LayoutParams(-1, dp(46)));
        search.setOnEditorActionListener((v, id, e) -> {
            load(search.getText().toString());
            return true;
        });

        mStatus = new TextView(this);
        mStatus.setTextColor(getResources().getColor(R.color.secondary_text));
        mStatus.setPadding(0, dp(10), 0, 0);
        root.addView(mStatus);
        mList = new LinearLayout(this);
        mList.setOrientation(LinearLayout.VERTICAL);
        root.addView(mList);
        setContentView(scroll);
        load("");
    }

    private static String get(String url) throws Exception {
        HttpURLConnection c = (HttpURLConnection) new URL(url).openConnection();
        c.setRequestProperty("User-Agent", "Zyntra-Android/1.0");
        c.setConnectTimeout(15000);
        c.setReadTimeout(20000);
        try (InputStream in = c.getInputStream()) {
            java.io.ByteArrayOutputStream out = new java.io.ByteArrayOutputStream();
            byte[] buf = new byte[16384];
            int n;
            while ((n = in.read(buf)) > 0) out.write(buf, 0, n);
            return out.toString("UTF-8");
        } finally {
            c.disconnect();
        }
    }

    private String facets() {
        JSONArray f = new JSONArray();
        f.put(new JSONArray().put("project_type:" + mType));
        if (!mHorizon) f.put(new JSONArray().put("versions:" + mVersion));
        if ("mod".equals(mType)) f.put(new JSONArray().put("categories:fabric"));
        return f.toString();
    }

    private void load(String query) {
        mStatus.setText("Загрузка…");
        mList.removeAllViews();
        if (mHorizon && "mod".equals(mType)) {
            new Thread(() -> {
                try {
                    JSONArray all = new JSONObject(get(HORIZON_INDEX)).getJSONArray("projects");
                    JSONArray hits = new JSONArray();
                    String q = query.toLowerCase(java.util.Locale.ROOT);
                    for (int i = 0; i < all.length(); i++) {
                        JSONObject p = all.getJSONObject(i);
                        if (!"mod".equals(p.optString("kind")) || p.optJSONArray("versions") == null || p.getJSONArray("versions").length() == 0) continue;
                        String text = (p.optString("name") + " " + p.optString("summary")).toLowerCase(java.util.Locale.ROOT);
                        if (!q.isEmpty() && !text.contains(q)) continue;
                        hits.put(new JSONObject().put("title", p.optString("name")).put("description", p.optString("summary"))
                                .put("downloads", p.optInt("downloads")).put("project_id", p.optString("id")).put("horizon", p));
                    }
                    mMain.post(() -> show(hits));
                } catch (Exception e) {
                    String why = String.valueOf(e.getMessage());
                    // horizon-rust's registry went with the project; Sunrise's lists mods for its own builds only.
                    mMain.post(() -> mStatus.setText(why.contains("404") || e instanceof java.io.FileNotFoundException
                            ? "Общего каталога модов для этой версии Horizon сейчас нет: прежний закрылся вместе с проектом Horizon."
                            : "Нет связи с каталогом Horizon: " + why));
                }
            }).start();
            return;
        }
        new Thread(() -> {
            try {
                String url = API + "/search?limit=30&index=" + (query.isEmpty() ? "downloads" : "relevance")
                        + "&query=" + URLEncoder.encode(query, "UTF-8") + "&facets=" + URLEncoder.encode(facets(), "UTF-8");
                JSONArray hits = new JSONObject(get(url)).getJSONArray("hits");
                mMain.post(() -> show(hits));
            } catch (Exception e) {
                mMain.post(() -> mStatus.setText("Нет связи с Modrinth: " + e.getMessage()));
            }
        }).start();
    }

    private void show(JSONArray hits) {
        mStatus.setText(hits.length() == 0 ? "Ничего не найдено для " + mVersion : "");
        for (int i = 0; i < hits.length(); i++) {
            JSONObject h = hits.optJSONObject(i);
            TextView t = new TextView(this);
            t.setText(Html.fromHtml("<b>" + Html.escapeHtml(h.optString("title")) + "</b><br><small><font color='#948AA0'>"
                    + Html.escapeHtml(h.optString("description")) + "<br>⬇ " + h.optInt("downloads") + "</font></small>"));
            t.setTextColor(getResources().getColor(R.color.primary_text));
            t.setTextSize(15);
            t.setBackgroundResource(R.drawable.zyntra_menu_item);
            t.setPadding(dp(18), dp(14), dp(18), dp(14));
            String id = h.optString("project_id");
            String name = h.optString("title");
            JSONObject horizon = h.optJSONObject("horizon");
            t.setOnClickListener(v -> {
                if (horizon != null) installHorizonMod(horizon);
                else install(id, name);
            });
            LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(-1, -2);
            lp.topMargin = dp(6);
            mList.addView(t, lp);
        }
    }

    /** The newest file of the project for this version, into mods/, shaderpacks/ or resourcepacks/. */
    private void install(String projectId, String name) {
        Toast.makeText(this, "Ставлю " + name + "…", Toast.LENGTH_SHORT).show();
        new Thread(() -> {
            try {
                String url = API + "/project/" + projectId + "/version?game_versions=" + URLEncoder.encode("[\"" + mVersion + "\"]", "UTF-8")
                        + ("mod".equals(mType) ? "&loaders=" + URLEncoder.encode("[\"fabric\"]", "UTF-8") : "");
                JSONArray versions = new JSONArray(get(url));
                if (versions.length() == 0) throw new Exception("нет файла для " + mVersion);
                JSONArray files = versions.getJSONObject(0).getJSONArray("files");
                JSONObject file = files.getJSONObject(0);
                for (int i = 0; i < files.length(); i++) if (files.getJSONObject(i).optBoolean("primary")) file = files.getJSONObject(i);
                File game = mHorizon ? getFilesDir() : Tools.getGameDirPath(ZyntraHome.profile());
                File dir = new File(game, folder());
                dir.mkdirs();
                File target = new File(dir, new File(file.getString("filename")).getName());
                HttpURLConnection c = (HttpURLConnection) new URL(file.getString("url")).openConnection();
                c.setRequestProperty("User-Agent", "Zyntra-Android/1.0");
                try (InputStream in = c.getInputStream(); OutputStream out = new FileOutputStream(target)) {
                    byte[] buf = new byte[65536];
                    int n;
                    while ((n = in.read(buf)) > 0) out.write(buf, 0, n);
                } finally {
                    c.disconnect();
                }
                switchOn(game, target.getName());
                mMain.post(() -> Toast.makeText(this, name + " установлен и включён", Toast.LENGTH_LONG).show());
            } catch (Exception e) {
                mMain.post(() -> Toast.makeText(this, "Не удалось: " + e.getMessage(), Toast.LENGTH_LONG).show());
            }
        }).start();
    }

    /** A resource pack goes on top of the list; a shader pack is picked (Horizon) or set in Iris. */
    private void switchOn(File game, String file) throws Exception {
        if ("resourcepack".equals(mType)) ZyntraFine.setPack(new File(game, "options.txt"), "file/" + file, true);
        else if ("shader".equals(mType)) {
            java.util.Map<String, String> k = new java.util.HashMap<>();
            if (mHorizon) {
                k.put("pickedShaderPack", file);
                ZyntraFine.setKeys(new File(game, "horizon-graphics.txt"), k);
            } else {
                File iris = new File(game, "config/iris.properties");
                java.util.List<String> lines = iris.exists() ? new java.util.ArrayList<>(java.nio.file.Files.readAllLines(iris.toPath())) : new java.util.ArrayList<>();
                lines.removeIf(l -> l.startsWith("shaderPack=") || l.startsWith("enableShaders="));
                lines.add("shaderPack=" + file);
                lines.add("enableShaders=true");
                iris.getParentFile().mkdirs();
                java.nio.file.Files.write(iris.toPath(), lines);
            }
        }
    }

    /** A Horizon mod from its registry: the newest file, its SHA-256 checked, switched on in
     *  horizon-mods.txt (as hz_mods.rs on the PC). */
    private void installHorizonMod(JSONObject project) {
        String name = project.optString("name");
        Toast.makeText(this, "Ставлю " + name + "…", Toast.LENGTH_SHORT).show();
        new Thread(() -> {
            try {
                JSONObject file = project.getJSONArray("versions").getJSONObject(0).getJSONObject("file");
                File dir = new File(getFilesDir(), "horizon-mods");
                dir.mkdirs();
                File target = new File(dir, new File(file.getString("name")).getName());
                HttpURLConnection c = (HttpURLConnection) new URL(file.getString("url")).openConnection();
                c.setRequestProperty("User-Agent", "Zyntra-Android/1.0");
                java.security.MessageDigest sha = java.security.MessageDigest.getInstance("SHA-256");
                try (InputStream in = c.getInputStream(); OutputStream out = new FileOutputStream(target)) {
                    byte[] buf = new byte[65536];
                    int n;
                    while ((n = in.read(buf)) > 0) {
                        out.write(buf, 0, n);
                        sha.update(buf, 0, n);
                    }
                } finally {
                    c.disconnect();
                }
                StringBuilder hex = new StringBuilder();
                for (byte b : sha.digest()) hex.append(String.format("%02x", b));
                if (!hex.toString().equalsIgnoreCase(file.optString("sha256"))) {
                    target.delete();
                    throw new Exception("контрольная сумма не совпала с каталогом Horizon, файл удалён");
                }
                File switches = new File(getFilesDir(), "horizon-mods.txt");
                java.util.Map<String, String> k = new java.util.HashMap<>();
                k.put("mod." + project.optString("id"), "true");
                ZyntraFine.setKeys(switches, k);
                mMain.post(() -> Toast.makeText(this, name + " установлен и включён", Toast.LENGTH_LONG).show());
            } catch (Exception e) {
                mMain.post(() -> Toast.makeText(this, "Не удалось: " + e.getMessage(), Toast.LENGTH_LONG).show());
            }
        }).start();
    }

    @SuppressWarnings("unused")
    private static byte[] utf8(String s) {
        return s.getBytes(StandardCharsets.UTF_8);
    }
}
