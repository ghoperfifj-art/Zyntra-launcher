package net.kdt.pojavlaunch.zyntra;

import android.app.Activity;
import android.content.Intent;
import android.graphics.Bitmap;
import android.graphics.BitmapFactory;
import android.graphics.drawable.BitmapDrawable;
import android.os.Bundle;
import android.widget.Button;
import android.widget.ImageView;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.Switch;
import android.widget.TextView;
import android.widget.Toast;

import androidx.core.content.res.ResourcesCompat;

import net.kdt.pojavlaunch.R;
import net.kdt.pojavlaunch.prefs.LauncherPreferences;

import java.io.File;
import java.io.FileOutputStream;
import java.io.InputStream;

/** «Скины», as on the PC: a skin file from the phone, slim or classic arms. Java versions get it
 *  as a resource pack, Horizon as its offline skin. */
public class SkinsActivity extends Activity {
    private static final int PICK = 1;
    private ImageView mPreview;
    private TextView mState;

    private int dp(int v) {
        return ZyntraHome.dp(this, v);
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
        title.setText("Скины");
        title.setTextSize(22);
        title.setTextColor(getResources().getColor(R.color.primary_text));
        title.setTypeface(ResourcesCompat.getFont(this, R.font.noto_sans_bold));
        root.addView(title);

        LinearLayout card = new LinearLayout(this);
        card.setOrientation(LinearLayout.VERTICAL);
        card.setBackgroundResource(R.drawable.zyntra_card);
        card.setPadding(dp(16), dp(16), dp(16), dp(16));
        LinearLayout.LayoutParams clp = new LinearLayout.LayoutParams(-1, -2);
        clp.topMargin = dp(12);
        root.addView(card, clp);

        mPreview = new ImageView(this);
        mPreview.setScaleType(ImageView.ScaleType.FIT_CENTER);
        card.addView(mPreview, new LinearLayout.LayoutParams(-1, dp(220)));
        mState = new TextView(this);
        mState.setTextColor(getResources().getColor(R.color.secondary_text));
        mState.setPadding(0, dp(8), 0, dp(8));
        card.addView(mState);

        Switch slim = new Switch(this);
        slim.setText("Тонкие руки (Alex)");
        slim.setTextColor(getResources().getColor(R.color.primary_text));
        slim.setChecked(LauncherPreferences.DEFAULT_PREF.getBoolean(ZyntraGame.SKIN_SLIM, false));
        slim.setOnCheckedChangeListener((b, on) -> {
            LauncherPreferences.DEFAULT_PREF.edit().putBoolean(ZyntraGame.SKIN_SLIM, on).apply();
            show();
        });
        card.addView(slim);

        Button choose = button("Выбрать файл скина (.png)");
        choose.setOnClickListener(v -> startActivityForResult(new Intent(Intent.ACTION_OPEN_DOCUMENT)
                .addCategory(Intent.CATEGORY_OPENABLE).setType("image/png"), PICK));
        card.addView(choose, lp());
        Button reset = button("Обычный скин");
        reset.setOnClickListener(v -> {
            ZyntraGame.skinFile(this).delete();
            show();
        });
        card.addView(reset, lp());

        TextView hint = new TextView(this);
        hint.setText("Скин виден тебе в игре. Другим игрокам на сервере без лицензии он не передаётся.");
        hint.setTextColor(getResources().getColor(R.color.secondary_text));
        hint.setPadding(0, dp(12), 0, 0);
        root.addView(hint);
        setContentView(scroll);
        show();
    }

    private Button button(String text) {
        Button b = new Button(this);
        b.setText(text);
        b.setAllCaps(false);
        b.setTextColor(getResources().getColor(R.color.primary_text));
        b.setBackgroundResource(R.drawable.zyntra_pill);
        return b;
    }

    private LinearLayout.LayoutParams lp() {
        LinearLayout.LayoutParams p = new LinearLayout.LayoutParams(-1, dp(46));
        p.topMargin = dp(8);
        return p;
    }

    private void show() {
        File f = ZyntraGame.skinFile(this);
        Bitmap bmp = f.exists() ? BitmapFactory.decodeFile(f.getAbsolutePath()) : null;
        if (bmp != null) {
            Bitmap front = front(bmp, LauncherPreferences.DEFAULT_PREF.getBoolean(ZyntraGame.SKIN_SLIM, false));
            BitmapDrawable d = new BitmapDrawable(getResources(), Bitmap.createScaledBitmap(front, front.getWidth() * 12, front.getHeight() * 12, false));
            d.setFilterBitmap(false);
            mPreview.setImageDrawable(d);
            mState.setText("Свой скин " + bmp.getWidth() + "×" + bmp.getHeight());
        } else {
            mPreview.setImageResource(R.drawable.ic_pojav_full);
            mState.setText("Обычный скин игры");
        }
    }

    /** The player seen from the front, as the PC's skin preview: head, body, arms and legs with
     *  their second layer (64×64 skins; 64×32 ones mirror the right arm and leg). */
    static Bitmap front(Bitmap skin, boolean slim) {
        Bitmap out = Bitmap.createBitmap(16, 32, Bitmap.Config.ARGB_8888);
        android.graphics.Canvas c = new android.graphics.Canvas(out);
        boolean modern = skin.getHeight() >= 64;
        int arm = slim ? 3 : 4;
        part(c, skin, 8, 8, 8, 8, 4, 0, false);           // head
        part(c, skin, 20, 20, 8, 12, 4, 8, false);        // body
        part(c, skin, 44, 20, arm, 12, 4 - arm, 8, false); // right arm (left on screen)
        if (modern) part(c, skin, 36, 52, arm, 12, 12, 8, false);
        else part(c, skin, 44, 20, arm, 12, 12, 8, true);
        part(c, skin, 4, 20, 4, 12, 4, 20, false);         // right leg
        if (modern) part(c, skin, 20, 52, 4, 12, 8, 20, false);
        else part(c, skin, 4, 20, 4, 12, 8, 20, true);
        part(c, skin, 40, 8, 8, 8, 4, 0, false);           // hat
        if (modern) {
            part(c, skin, 20, 36, 8, 12, 4, 8, false);     // jacket
            part(c, skin, 44, 36, arm, 12, 4 - arm, 8, false);
            part(c, skin, 52, 52, arm, 12, 12, 8, false);
            part(c, skin, 4, 36, 4, 12, 4, 20, false);
            part(c, skin, 4, 52, 4, 12, 8, 20, false);
        }
        return out;
    }

    private static void part(android.graphics.Canvas c, Bitmap skin, int sx, int sy, int w, int h, int dx, int dy, boolean mirror) {
        if (sx + w > skin.getWidth() || sy + h > skin.getHeight()) return;
        Bitmap piece = Bitmap.createBitmap(skin, sx, sy, w, h);
        if (mirror) {
            android.graphics.Matrix m = new android.graphics.Matrix();
            m.preScale(-1, 1);
            piece = Bitmap.createBitmap(piece, 0, 0, w, h, m, false);
        }
        c.drawBitmap(piece, dx, dy, null);
    }

    @Override
    protected void onActivityResult(int request, int result, Intent data) {
        super.onActivityResult(request, result, data);
        if (request != PICK || result != RESULT_OK || data == null || data.getData() == null) return;
        try (InputStream in = getContentResolver().openInputStream(data.getData())) {
            Bitmap bmp = BitmapFactory.decodeStream(in);
            if (bmp == null || bmp.getWidth() != 64 || (bmp.getHeight() != 64 && bmp.getHeight() != 32)) {
                Toast.makeText(this, "Нужен скин Minecraft: PNG 64×64 или 64×32", Toast.LENGTH_LONG).show();
                return;
            }
            try (FileOutputStream out = new FileOutputStream(ZyntraGame.skinFile(this))) {
                bmp.compress(Bitmap.CompressFormat.PNG, 100, out);
            }
            show();
        } catch (Exception e) {
            Toast.makeText(this, "Не удалось открыть: " + e.getMessage(), Toast.LENGTH_LONG).show();
        }
    }
}
