package net.kdt.pojavlaunch.zyntra;

import android.app.Activity;
import android.app.AlertDialog;
import android.content.ClipData;
import android.content.ClipboardManager;
import android.content.Context;
import android.content.Intent;
import android.graphics.Typeface;
import android.os.Bundle;
import android.text.InputType;
import android.view.Gravity;
import android.view.View;
import android.view.inputmethod.EditorInfo;
import android.widget.Button;
import android.widget.EditText;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;
import android.widget.Toast;

import androidx.core.content.res.ResourcesCompat;

import net.kdt.pojavlaunch.R;
import net.kdt.pojavlaunch.extra.ExtraConstants;
import net.kdt.pojavlaunch.extra.ExtraCore;

import org.json.JSONArray;
import org.json.JSONObject;

import java.io.File;
import java.io.FileOutputStream;
import java.nio.charset.StandardCharsets;

/**
 * The «Друзья» page of Zyntra for PC (src/app.rs `friends_page`) on a phone: this player's code,
 * adding a friend by theirs, the list with statuses, and a friend's card with «Присоединиться».
 */
public class FriendsActivity extends Activity {
    private FriendsHub mHub;
    private LinearLayout mList;
    private TextView mError;

    private int dp(int v) {
        return Math.round(v * getResources().getDisplayMetrics().density);
    }

    private int color(int id) {
        return getResources().getColor(id);
    }

    private TextView text(CharSequence s, int sizeSp, int colorId, boolean bold) {
        TextView t = new TextView(this);
        t.setText(s);
        t.setTextSize(sizeSp);
        t.setTextColor(color(colorId));
        if (bold) t.setTypeface(ResourcesCompat.getFont(this, R.font.noto_sans_bold));
        return t;
    }

    private LinearLayout card() {
        LinearLayout c = new LinearLayout(this);
        c.setOrientation(LinearLayout.VERTICAL);
        c.setBackgroundResource(R.drawable.zyntra_card);
        c.setPadding(dp(16), dp(16), dp(16), dp(16));
        LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(-1, -2);
        lp.topMargin = dp(12);
        c.setLayoutParams(lp);
        return c;
    }

    private Button pill(String label) {
        Button b = new Button(this);
        b.setText(label);
        b.setAllCaps(false);
        b.setTextColor(color(R.color.primary_text));
        b.setBackgroundResource(R.drawable.zyntra_pill);
        b.setPadding(dp(16), 0, dp(16), 0);
        return b;
    }

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        mHub = FriendsHub.get(this);
        mHub.start();

        ScrollView scroll = new ScrollView(this);
        scroll.setBackgroundColor(color(R.color.background_app));
        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setPadding(dp(16), dp(16), dp(16), dp(24));
        scroll.addView(root);

        root.addView(text("Друзья", 22, R.color.primary_text, true));

        // Твой код друга
        LinearLayout mine = card();
        mine.addView(text("Твой код друга", 16, R.color.primary_text, true));
        TextView code = text(mHub.code, 15, R.color.minebutton_color, false);
        code.setPadding(0, dp(6), 0, dp(10));
        code.setTextIsSelectable(true);
        mine.addView(code);
        Button copy = pill("Скопировать код");
        copy.setOnClickListener(v -> {
            ClipboardManager cm = (ClipboardManager) getSystemService(Context.CLIPBOARD_SERVICE);
            cm.setPrimaryClip(ClipData.newPlainText("Zyntra", mHub.code));
            Toast.makeText(this, "Код скопирован", Toast.LENGTH_SHORT).show();
        });
        mine.addView(copy, new LinearLayout.LayoutParams(-2, dp(44)));
        TextView hint = text("Друг вводит этот код у себя и сразу появляется у тебя в списке. Работает и с Zyntra на ПК.", 12, R.color.secondary_text, false);
        hint.setPadding(0, dp(10), 0, 0);
        mine.addView(hint);
        root.addView(mine);

        // Добавить друга
        LinearLayout add = card();
        LinearLayout row = new LinearLayout(this);
        row.setOrientation(LinearLayout.HORIZONTAL);
        row.setGravity(Gravity.CENTER_VERTICAL);
        EditText input = new EditText(this);
        input.setHint("Код друга");
        input.setSingleLine(true);
        input.setInputType(InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_FLAG_CAP_CHARACTERS);
        input.setImeOptions(EditorInfo.IME_ACTION_DONE);
        input.setTextColor(color(R.color.primary_text));
        input.setHintTextColor(color(R.color.secondary_text));
        input.setBackgroundResource(R.drawable.zyntra_field);
        input.setPadding(dp(12), 0, dp(12), 0);
        row.addView(input, new LinearLayout.LayoutParams(0, dp(46), 1));
        Button addButton = pill("Добавить");
        LinearLayout.LayoutParams blp = new LinearLayout.LayoutParams(-2, dp(46));
        blp.leftMargin = dp(8);
        row.addView(addButton, blp);
        add.addView(row);
        mError = text("", 12, R.color.secondary_text, false);
        mError.setPadding(0, dp(6), 0, 0);
        add.addView(mError);
        Runnable doAdd = () -> {
            String err = mHub.add(input.getText().toString());
            mError.setTextColor(err == null ? color(R.color.secondary_text) : 0xFFF47280);
            mError.setText(err == null ? "Друг добавлен: он увидит тебя у себя сам" : err);
            if (err == null) input.setText("");
            render();
        };
        addButton.setOnClickListener(v -> doAdd.run());
        input.setOnEditorActionListener((v, id, e) -> {
            doAdd.run();
            return true;
        });
        root.addView(add);

        root.addView(serverCard());

        mList = new LinearLayout(this);
        mList.setOrientation(LinearLayout.VERTICAL);
        root.addView(mList);

        TextView vpn = text("Сервер друга работает через сервис для друзей: если не заходит, включи VPN.", 12, R.color.secondary_text, false);
        vpn.setPadding(0, dp(14), 0, 0);
        root.addView(vpn);

        setContentView(scroll);
        render();
    }

    private TextView mServerState;
    private Button mServerButton;
    private Button mPlayOwn;

    /** «Мой сервер», as on the PC: world, mode, players, open or close, play on it. */
    private LinearLayout serverCard() {
        LinearLayout c = card();
        c.addView(text("Мой сервер", 16, R.color.primary_text, true));
        c.addView(text("Версия как на главной: обычная или Horizon. Войти могут только твои друзья. Мир из одиночной игры копируется, после закрытия возвращается обратно.", 12, R.color.secondary_text, false));
        EditText world = new EditText(this);
        world.setHint("Название мира");
        world.setText(net.kdt.pojavlaunch.prefs.LauncherPreferences.DEFAULT_PREF.getString("zyntra_server_world", "Мир друзей"));
        world.setSingleLine(true);
        world.setTextColor(color(R.color.primary_text));
        world.setHintTextColor(color(R.color.secondary_text));
        world.setBackgroundResource(R.drawable.zyntra_field);
        world.setPadding(dp(12), 0, dp(12), 0);
        LinearLayout.LayoutParams wl = new LinearLayout.LayoutParams(-1, dp(46));
        wl.topMargin = dp(10);
        c.addView(world, wl);
        Button pickWorld = pill("Выбрать готовый мир");
        pickWorld.setOnClickListener(v -> {
            java.util.List<String> names = ZyntraServer.worlds(this);
            if (names.isEmpty()) {
                Toast.makeText(this, "Готовых миров пока нет: сервер создаст новый", Toast.LENGTH_LONG).show();
                return;
            }
            new AlertDialog.Builder(this).setTitle("Мир для сервера")
                    .setItems(names.toArray(new String[0]), (d, i) -> world.setText(names.get(i))).show();
        });
        LinearLayout.LayoutParams pw = new LinearLayout.LayoutParams(-1, dp(44));
        pw.topMargin = dp(8);
        c.addView(pickWorld, pw);
        android.widget.Switch creative = new android.widget.Switch(this);
        creative.setText("Творческий режим");
        creative.setTextColor(color(R.color.primary_text));
        creative.setPadding(0, dp(10), 0, dp(4));
        creative.setChecked(net.kdt.pojavlaunch.prefs.LauncherPreferences.DEFAULT_PREF.getBoolean("zyntra_server_creative", false));
        c.addView(creative);
        TextView playersLabel = text("", 13, R.color.secondary_text, false);
        c.addView(playersLabel);
        android.widget.SeekBar players = new android.widget.SeekBar(this);
        players.setMax(18);
        players.setProgress(net.kdt.pojavlaunch.prefs.LauncherPreferences.DEFAULT_PREF.getInt("zyntra_server_max", 5) - 2);
        players.setProgressTintList(android.content.res.ColorStateList.valueOf(color(R.color.minebutton_color)));
        players.setThumbTintList(android.content.res.ColorStateList.valueOf(color(R.color.minebutton_color)));
        Runnable label = () -> playersLabel.setText("Игроков: до " + (players.getProgress() + 2));
        label.run();
        players.setOnSeekBarChangeListener(new android.widget.SeekBar.OnSeekBarChangeListener() {
            public void onProgressChanged(android.widget.SeekBar s, int p, boolean u) { label.run(); }
            public void onStartTrackingTouch(android.widget.SeekBar s) { }
            public void onStopTrackingTouch(android.widget.SeekBar s) { }
        });
        c.addView(players);
        c.addView(text("Права оператора", 13, R.color.secondary_text, false));
        android.widget.RadioGroup ops = new android.widget.RadioGroup(this);
        String[][] opsChoices = {{"me", "Только мне"}, {"all", "Всем"}, {"picked", "Выбранным друзьям"}};
        String opsNow = net.kdt.pojavlaunch.prefs.LauncherPreferences.DEFAULT_PREF.getString("zyntra_server_ops", "me");
        for (int i = 0; i < opsChoices.length; i++) {
            android.widget.RadioButton b = new android.widget.RadioButton(this);
            b.setId(1000 + i);
            b.setText(opsChoices[i][1]);
            b.setTextColor(color(R.color.primary_text));
            b.setButtonTintList(android.content.res.ColorStateList.valueOf(color(R.color.minebutton_color)));
            ops.addView(b);
            if (opsChoices[i][0].equals(opsNow)) ops.check(b.getId());
        }
        c.addView(ops);
        Button opsPicked = pill("Выбрать друзей");
        LinearLayout.LayoutParams po = new LinearLayout.LayoutParams(-1, dp(44));
        po.topMargin = dp(4);
        c.addView(opsPicked, po);
        opsPicked.setVisibility(opsNow.equals("picked") ? View.VISIBLE : View.GONE);
        ops.setOnCheckedChangeListener((g, id) -> {
            String choice = opsChoices[id - 1000][0];
            net.kdt.pojavlaunch.prefs.LauncherPreferences.DEFAULT_PREF.edit().putString("zyntra_server_ops", choice).apply();
            opsPicked.setVisibility(choice.equals("picked") ? View.VISIBLE : View.GONE);
        });
        opsPicked.setOnClickListener(v -> pickOps());
        mServerState = text("", 13, R.color.secondary_text, false);
        mServerState.setPadding(0, dp(8), 0, dp(8));
        c.addView(mServerState);
        mServerButton = new com.kdt.mcgui.MineButton(this);
        c.addView(mServerButton, new LinearLayout.LayoutParams(-1, dp(54)));
        mPlayOwn = pill("Играть на своём сервере");
        LinearLayout.LayoutParams pl = new LinearLayout.LayoutParams(-1, dp(44));
        pl.topMargin = dp(8);
        c.addView(mPlayOwn, pl);
        mPlayOwn.setOnClickListener(v -> join("127.0.0.1:" + ZyntraServer.PORT, ZyntraServer.horizon(), "", ZyntraServer.mods()));
        mServerButton.setOnClickListener(v -> {
            ZyntraServer.State st = ZyntraServer.state();
            if (st == ZyntraServer.State.ON || st == ZyntraServer.State.STARTING) {
                new Thread(() -> {
                    ZyntraServer.stop(this);
                    runOnUiThread(this::renderServer);
                }).start();
                return;
            }
            net.kdt.pojavlaunch.prefs.LauncherPreferences.DEFAULT_PREF.edit()
                    .putString("zyntra_server_world", world.getText().toString())
                    .putBoolean("zyntra_server_creative", creative.isChecked())
                    .putInt("zyntra_server_max", players.getProgress() + 2).apply();
            String w = world.getText().toString();
            boolean cr = creative.isChecked();
            int max = players.getProgress() + 2;
            new Thread(() -> ZyntraServer.open(this, w, cr, max, () -> runOnUiThread(this::renderServer))).start();
            renderServer();
        });
        renderServer();
        return c;
    }

    /** The friends who get operator rights with «Выбранным друзьям». */
    private void pickOps() {
        java.util.List<String> names = new java.util.ArrayList<>();
        for (FriendsHub.Friend f : mHub.friends()) if (f.name != null && !f.name.isEmpty()) names.add(f.name);
        if (names.isEmpty()) {
            Toast.makeText(this, "Друзей пока нет — права будут только у тебя", Toast.LENGTH_SHORT).show();
            return;
        }
        java.util.Set<String> picked = new java.util.HashSet<>(net.kdt.pojavlaunch.prefs.LauncherPreferences.DEFAULT_PREF
                .getStringSet("zyntra_server_op_friends", java.util.Collections.emptySet()));
        boolean[] on = new boolean[names.size()];
        for (int i = 0; i < on.length; i++) on[i] = picked.contains(names.get(i));
        new android.app.AlertDialog.Builder(this)
                .setTitle("Права оператора")
                .setMultiChoiceItems(names.toArray(new String[0]), on, (d, i, checked) -> {
                    if (checked) picked.add(names.get(i)); else picked.remove(names.get(i));
                })
                .setPositiveButton("Готово", (d, w) -> net.kdt.pojavlaunch.prefs.LauncherPreferences.DEFAULT_PREF.edit()
                        .putStringSet("zyntra_server_op_friends", picked).apply())
                .show();
    }

    private void renderServer() {
        if (mServerState == null) return;
        ZyntraServer.State st = ZyntraServer.state();
        switch (st) {
            case ON:
                mServerState.setTextColor(0xFF60DA92);
                mServerState.setText("Открыт: " + ZyntraServer.message() + "\nДрузья видят адрес у себя и заходят кнопкой «Подключиться»");
                mServerButton.setText("Закрыть сервер");
                break;
            case STARTING:
                mServerState.setTextColor(color(R.color.minebutton_color));
                mServerState.setText(ZyntraServer.message() + "…");
                mServerButton.setText("Отменить");
                break;
            case FAILED:
                mServerState.setTextColor(0xFFF47280);
                mServerState.setText(ZyntraServer.message());
                mServerButton.setText("▶  Открыть сервер");
                break;
            default:
                mServerState.setTextColor(color(R.color.secondary_text));
                mServerState.setText("Сервер работает на этом телефоне, пока он открыт. Для стабильной работы нужен VPN.");
                mServerButton.setText("▶  Открыть сервер");
        }
        mPlayOwn.setVisibility(st == ZyntraServer.State.ON ? View.VISIBLE : View.GONE);
    }

    @Override
    protected void onResume() {
        super.onResume();
        mHub.setListener(() -> {
            render();
            renderServer();
        });
        mHub.refresh();
    }

    @Override
    protected void onPause() {
        super.onPause();
        mHub.setListener(null);
    }

    /** «В сети», «Играет у X», «Сервер открыт» or «Не в сети», as on the PC. */
    static String statusLine(FriendsHub.Status s) {
        if (s == null || !s.online) return "Не в сети";
        JSONObject p = s.presence;
        if (p.optString("address", null) != null && !p.isNull("address")) return "Сервер открыт · " + p.optString("game");
        if (!p.isNull("visiting") && !p.optString("visiting").isEmpty()) return "Играет у " + p.optString("visiting");
        if (p.optBoolean("playing")) return "Играет · " + p.optString("game");
        return "В сети" + (p.optString("game").isEmpty() ? "" : " · " + p.optString("game"));
    }

    private void render() {
        if (mList == null) return;
        mList.removeAllViews();
        if (mHub.error() != null) {
            TextView e = text(mHub.error(), 12, R.color.secondary_text, false);
            e.setTextColor(0xFFF47280);
            e.setPadding(0, dp(12), 0, 0);
            mList.addView(e);
        }
        LinearLayout c = card();
        c.addView(text("Список", 16, R.color.primary_text, true));
        if (mHub.friends().isEmpty()) {
            TextView none = text("Пока никого: отправь другу свой код", 13, R.color.secondary_text, false);
            none.setPadding(0, dp(8), 0, 0);
            c.addView(none);
        }
        for (FriendsHub.Friend f : mHub.friends()) {
            FriendsHub.Status s = mHub.status(f.code);
            LinearLayout item = new LinearLayout(this);
            item.setOrientation(LinearLayout.VERTICAL);
            item.setBackgroundResource(R.drawable.zyntra_menu_item);
            item.setPadding(dp(14), dp(12), dp(14), dp(12));
            TextView name = text((s != null && s.online ? "● " : "○ ") + (f.name == null || f.name.isEmpty() ? f.code : f.name), 15, R.color.primary_text, true);
            if (s != null && s.online) name.setTextColor(0xFF60DA92);
            item.addView(name);
            item.addView(text(statusLine(s), 12, R.color.secondary_text, false));
            item.setOnClickListener(v -> details(f));
            LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(-1, -2);
            lp.topMargin = dp(6);
            c.addView(item, lp);
        }
        mList.addView(c);
    }

    /** A friend's card, as the PC's `friend_details`: status, version, world, players, and a big
     *  «Подключиться» while a server is open (theirs, or the one they play on). */
    private void details(FriendsHub.Friend f) {
        FriendsHub.Status s = mHub.status(f.code);
        JSONObject p = s == null ? new JSONObject() : s.presence;
        boolean online = s != null && s.online;
        boolean hosting = online && !p.isNull("address") && !p.optString("address").isEmpty();
        String address = null;
        String host = p.optString("name");
        if (hosting) address = p.optString("address");
        else if (online && !p.isNull("visiting_address") && !p.optString("visiting_address").isEmpty()) {
            address = p.optString("visiting_address");
            host = p.optString("visiting");
        }
        if (host.equals(mHub.myName())) address = null; // this player's own server
        String block = null;
        if (address != null) {
            JSONArray allowed = p.optJSONArray("allowed");
            boolean in = false;
            for (int i = 0; allowed != null && i < allowed.length(); i++) in |= allowed.optString(i).equals(mHub.myName());
            if (mHub.myName().isEmpty()) block = "Сначала введи ник на главной";
            else if (hosting && !in) block = host + " должен добавить тебя в друзья";
            else if (hosting && p.optInt("max_players") > 0 && p.optJSONArray("players") != null
                    && p.optJSONArray("players").length() >= p.optInt("max_players")) block = "Сервер заполнен";
        }

        android.app.Dialog dialog = new android.app.Dialog(this);
        dialog.requestWindowFeature(android.view.Window.FEATURE_NO_TITLE);
        LinearLayout c = new LinearLayout(this);
        c.setOrientation(LinearLayout.VERTICAL);
        c.setBackgroundResource(R.drawable.zyntra_card);
        c.setPadding(dp(20), dp(20), dp(20), dp(20));
        TextView name = text((online ? "● " : "○ ") + (f.name == null || f.name.isEmpty() ? "Друг" : f.name), 20, R.color.primary_text, true);
        if (online) name.setTextColor(0xFF60DA92);
        c.addView(name);
        c.addView(text(statusLine(s), 13, R.color.secondary_text, false));
        StringBuilder rows = new StringBuilder();
        rows.append("Версия:  ").append(p.optString("game").isEmpty() ? "не выбрана" : p.optString("game"));
        if (hosting) {
            JSONArray players = p.optJSONArray("players");
            StringBuilder names = new StringBuilder();
            for (int i = 0; players != null && i < players.length(); i++) names.append(i == 0 ? "" : ", ").append(players.optString(i));
            rows.append("\nМир:  ").append(p.optString("world"));
            rows.append("\nИгроки:  ").append(players == null ? 0 : players.length()).append(" из ").append(p.optInt("max_players"))
                    .append(names.length() == 0 ? "" : ": " + names);
        }
        TextView info = text(rows.toString(), 14, R.color.primary_text, false);
        info.setPadding(0, dp(14), 0, dp(14));
        info.setLineSpacing(dp(4), 1f);
        c.addView(info);

        com.kdt.mcgui.MineButton join = new com.kdt.mcgui.MineButton(this);
        join.setText(address == null ? "Сервер закрыт" : block == null ? "▶  Подключиться" : "Нельзя подключиться");
        join.setEnabled(address != null && block == null);
        c.addView(join, new LinearLayout.LayoutParams(-1, dp(54)));
        TextView note = text(block != null ? block
                : address == null ? "Подключиться можно, когда друг откроет сервер"
                : hosting ? "Сервер игрока " + host : "Вход на сервер игрока " + host, 12, R.color.secondary_text, false);
        if (block != null) note.setTextColor(0xFFF47280);
        note.setPadding(0, dp(8), 0, dp(4));
        c.addView(note);
        if (address != null && block == null) {
            final String target = address;
            final String direct = hosting ? p.optString("direct", "") : "";
            final boolean horizon = p.optBoolean("horizon");
            final String gameId = p.optString("game_id");
            join.setOnClickListener(v -> {
                dialog.dismiss();
                // Directly over Stealth VPN when both are on it and the server answers, else the tunnel.
                new Thread(() -> {
                    String chosen = target;
                    if (!direct.isEmpty() && direct.contains(":") && ZyntraServer.vpnAddress() != null) {
                        try (java.net.Socket probe = new java.net.Socket()) {
                            int colon = direct.lastIndexOf(':');
                            probe.connect(new java.net.InetSocketAddress(direct.substring(0, colon), Integer.parseInt(direct.substring(colon + 1))), 1500);
                            chosen = direct;
                        } catch (Exception ignored) {
                        }
                    }
                    final String to = chosen;
                    runOnUiThread(() -> join(to, horizon, gameId, p.optJSONArray("mods")));
                }).start();
            });
        }
        Button remove = pill("Удалить из друзей");
        remove.setOnClickListener(v -> new AlertDialog.Builder(this)
                .setMessage("Удалить друга из списка?")
                .setPositiveButton("Удалить", (d2, w2) -> {
                    mHub.remove(f.code);
                    dialog.dismiss();
                    render();
                })
                .setNegativeButton("Отмена", null).show());
        LinearLayout.LayoutParams rl = new LinearLayout.LayoutParams(-1, dp(44));
        rl.topMargin = dp(10);
        c.addView(remove, rl);
        dialog.setContentView(c);
        if (dialog.getWindow() != null) {
            dialog.getWindow().setBackgroundDrawable(new android.graphics.drawable.ColorDrawable(0));
            dialog.getWindow().setLayout((int) (getResources().getDisplayMetrics().widthPixels * 0.92), -2);
        }
        dialog.show();
    }

    /** Java versions start with the server (Tools reads zyntra-join.txt); Horizon gets the address to paste. */
    private void join(String address, boolean horizon, String gameId, JSONArray mods) {
        // The server lets in only its whitelist's names: this player's nickname, as an account.
        String nick = ZyntraHome.nick();
        if (!ZyntraHome.validNick(nick)) {
            Toast.makeText(this, "Сначала введи ник на главной", Toast.LENGTH_LONG).show();
            return;
        }
        ExtraCore.setValue(ExtraConstants.MOJANG_LOGIN_TODO, new String[]{nick, ""});
        // The same game as the server, or it refuses the player: Horizon for a Horizon server,
        // else the friend's version (downloaded at the start if it isn't here yet).
        net.kdt.pojavlaunch.prefs.LauncherPreferences.DEFAULT_PREF.edit().putBoolean(ZyntraHome.HORIZON, horizon).apply();
        if (horizon) {
            java.util.List<String> ids = new java.util.ArrayList<>();
            for (int i = 0; mods != null && i < mods.length(); i++) ids.add(mods.optJSONObject(i) == null ? "" : mods.optJSONObject(i).optString("id"));
            ZyntraGame.startHorizon(this, address, ids);
            finish();
            return;
        }
        if (!gameId.isEmpty() && !gameId.equals(ZyntraHome.currentVersion()) && !address.startsWith("127.0.0.1")) {
            ZyntraHome.setVersion(gameId);
            Toast.makeText(this, "Версия переключена на " + gameId + ", как у друга", Toast.LENGTH_LONG).show();
        }
        ZyntraGame.prepareJava(this);
        try (FileOutputStream out = new FileOutputStream(joinFile())) {
            out.write(address.getBytes(StandardCharsets.UTF_8));
        } catch (Exception e) {
            Toast.makeText(this, "Не удалось: " + e.getMessage(), Toast.LENGTH_LONG).show();
            return;
        }
        ExtraCore.setValue(ExtraConstants.LAUNCH_GAME, true);
        finish();
    }

    static File joinFile() {
        return new File(net.kdt.pojavlaunch.Tools.DIR_DATA, "zyntra-join.txt");
    }

    /** The server to join at this start, once: read and removed by Tools when the game starts. */
    public static String takeJoin() {
        File f = joinFile();
        if (!f.exists()) return null;
        try {
            byte[] data = java.nio.file.Files.readAllBytes(f.toPath());
            f.delete();
            String s = new String(data, StandardCharsets.UTF_8).trim();
            return s.isEmpty() ? null : s;
        } catch (Exception e) {
            f.delete();
            return null;
        }
    }

    @SuppressWarnings("unused")
    private static View spacer(Context c) {
        return new View(c);
    }
}
