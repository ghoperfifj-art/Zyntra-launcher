package net.kdt.pojavlaunch.zyntra;

import android.app.Activity;
import android.content.Intent;
import android.os.Bundle;
import android.view.Gravity;
import android.widget.CompoundButton;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.Switch;
import android.widget.TextView;

import androidx.core.content.res.ResourcesCompat;

import net.kdt.pojavlaunch.CustomControlsActivity;
import net.kdt.pojavlaunch.R;
import net.kdt.pojavlaunch.Tools;
import net.kdt.pojavlaunch.prefs.LauncherPreferences;

/** «Настройки», as in Zyntra for PC: brightness, controls, logs, the game folder; Amethyst's own
 *  settings (renderer, Java, controls' look) stay one tap away under «Дополнительно». */
public class ZyntraSettingsActivity extends Activity {
    /** Set when «Дополнительно» is tapped: the home page opens Amethyst's settings. */
    static boolean sOpenAdvanced;

    public static boolean consumeAdvanced() {
        boolean v = sOpenAdvanced;
        sOpenAdvanced = false;
        return v;
    }

    private int dp(int v) {
        return ZyntraHome.dp(this, v);
    }

    private TextView row(LinearLayout parent, String title, String hint, Runnable action) {
        TextView t = new TextView(this);
        t.setText(android.text.Html.fromHtml("<b>" + title + "</b>" + (hint == null ? "" : "<br><small><font color='#948AA0'>" + hint + "</font></small>")));
        t.setTextColor(getResources().getColor(R.color.primary_text));
        t.setTextSize(15);
        t.setBackgroundResource(R.drawable.zyntra_menu_item);
        t.setPadding(dp(18), dp(16), dp(18), dp(16));
        t.setGravity(Gravity.CENTER_VERTICAL);
        if (action != null) t.setOnClickListener(v -> action.run());
        parent.addView(t, new LinearLayout.LayoutParams(-1, -2));
        return t;
    }

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        ScrollView scroll = new ScrollView(this);
        scroll.setBackgroundColor(getResources().getColor(R.color.background_app));
        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setPadding(dp(16), dp(16), dp(16), dp(24));
        scroll.addView(root);

        TextView title = new TextView(this);
        title.setText("Настройки");
        title.setTextSize(22);
        title.setTextColor(getResources().getColor(R.color.primary_text));
        title.setTypeface(ResourcesCompat.getFont(this, R.font.noto_sans_bold));
        title.setPadding(0, 0, 0, dp(8));
        root.addView(title);

        LinearLayout card = new LinearLayout(this);
        card.setOrientation(LinearLayout.VERTICAL);
        card.setBackgroundResource(R.drawable.zyntra_card);
        card.setPadding(dp(8), dp(8), dp(8), dp(8));
        root.addView(card);

        // Яркость на максимум
        Switch gamma = new Switch(this);
        gamma.setText(android.text.Html.fromHtml("<b>Яркость на максимум</b><br><small><font color='#948AA0'>Гамма 1000000: в темноте всё видно. В 1.19 и новее игра принимает не больше обычного максимума</font></small>"));
        gamma.setTextColor(getResources().getColor(R.color.primary_text));
        gamma.setTextSize(15);
        gamma.setBackgroundResource(R.drawable.zyntra_menu_item);
        gamma.setPadding(dp(18), dp(16), dp(18), dp(16));
        gamma.setChecked(LauncherPreferences.DEFAULT_PREF.getBoolean(ZyntraHome.GAMMA, false));
        gamma.setOnCheckedChangeListener((CompoundButton b, boolean on) ->
                LauncherPreferences.DEFAULT_PREF.edit().putBoolean(ZyntraHome.GAMMA, on).apply());
        card.addView(gamma, new LinearLayout.LayoutParams(-1, -2));

        TextView fine = row(card, "Zyntra Fine (Horizon OptiFine)", "Графика: " + ZyntraFine.PRESETS[ZyntraFine.preset()], null);
        fine.setOnClickListener(v -> new android.app.AlertDialog.Builder(this)
                .setTitle("Zyntra Fine")
                .setSingleChoiceItems(ZyntraFine.PRESETS, ZyntraFine.preset(), (d, which) -> {
                    LauncherPreferences.DEFAULT_PREF.edit().putInt(ZyntraFine.PRESET, which).apply();
                    fine.setText(android.text.Html.fromHtml("<b>Zyntra Fine (Horizon OptiFine)</b><br><small><font color='#948AA0'>Графика: "
                            + ZyntraFine.PRESETS[which] + "</font></small>"));
                    d.dismiss();
                }).show());
        row(card, "Управление", "Кнопки на экране для Java-версий", () -> startActivity(new Intent(this, CustomControlsActivity.class)));
        row(card, "Логи игры", "Отправить последний лог", () -> Tools.shareLog(this));
        row(card, "Папка игры", null, () -> {
            try {
                Tools.openPath(this, Tools.getGameDirPath(ZyntraHome.profile()), false);
            } catch (Exception e) {
                android.widget.Toast.makeText(this, "Папка недоступна: " + e.getMessage(), android.widget.Toast.LENGTH_LONG).show();
            }
        });
        row(card, "Дополнительно", "Рендерер, Java и прочее для опытных", () -> {
            sOpenAdvanced = true;
            finish();
        });
        // The version, as under the PC sidebar.
        TextView version = new TextView(this);
        String name = "";
        try {
            name = getPackageManager().getPackageInfo(getPackageName(), 0).versionName;
        } catch (Exception ignored) {
        }
        version.setText("Zyntra Launcher " + name + " · без рекламы");
        version.setTextColor(getResources().getColor(R.color.secondary_text));
        version.setGravity(Gravity.CENTER);
        version.setPadding(0, dp(18), 0, 0);
        root.addView(version);
        setContentView(scroll);
    }
}
