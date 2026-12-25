package net.kdt.pojavlaunch.zyntra;

import android.content.Context;
import android.content.SharedPreferences;
import android.os.Handler;
import android.os.Looper;

import org.json.JSONArray;
import org.json.JSONObject;

import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import java.security.SecureRandom;
import java.util.ArrayList;
import java.io.File;
import java.util.HashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;

/**
 * Zyntra friends, the same as in Zyntra for PC (src/friends.rs): each launcher posts its status
 * to its own secret ntfy.sh topic (the friend code) and reads its friends' topics. Adding a
 * friend leaves «I added you» in their invite topic, and their launcher adds this one back.
 * A phone can't open a server (Horizon has none for Android): it joins its friends' servers.
 */
public final class FriendsHub {
    private static final String NTFY = "https://ntfy.sh";
    /** A status is repeated this often while nothing changes. */
    private static final long REPEAT_MS = 5 * 60 * 1000;
    private static final long POLL_MS = 30 * 1000;
    private static final long INVITE_POLL_MS = 2 * 60 * 1000;
    /** A friend with no status for this long is offline. */
    private static final long STALE_SECS = 7 * 60;
    /** Skins: sent again within ntfy.sh's 12-hour cache, read every few minutes (as friends.rs). */
    private static final long SKIN_REPEAT_MS = 6 * 60 * 60 * 1000;
    private static final long SKIN_POLL_MS = 5 * 60 * 1000;
    private static final int SKIN_MAX = 4000;

    public static final class Friend {
        public final String code;
        public String name;

        Friend(String code, String name) {
            this.code = code;
            this.name = name;
        }
    }

    /** A friend's latest status and whether it is recent. */
    public static final class Status {
        public final JSONObject presence;
        public final boolean online;

        Status(JSONObject presence, boolean online) {
            this.presence = presence;
            this.online = online;
        }
    }

    private static FriendsHub sInstance;

    public static synchronized FriendsHub get(Context context) {
        if (sInstance == null) sInstance = new FriendsHub(context.getApplicationContext());
        return sInstance;
    }

    private final SharedPreferences mPrefs;
    public final String code;
    private final List<Friend> mFriends = new ArrayList<>();
    private final List<String> mInvites = new ArrayList<>();
    private final Map<String, Object[]> mSeen = new HashMap<>();
    private final Handler mMain = new Handler(Looper.getMainLooper());
    private volatile String mName = "";
    private volatile String mGame = "";
    private volatile String mGameId = "";
    /** While this phone's server is open: its address, world, who plays, how many fit, who may. */
    private volatile String mAddress;
    private volatile String mWorld = "";
    private volatile JSONArray mPlayers = new JSONArray();
    private volatile int mMaxPlayers;
    private volatile JSONArray mAllowed = new JSONArray();
    private volatile String mError;
    private volatile boolean mRefresh = true;
    private Runnable mListener;
    private boolean mStarted;

    /** This player's skin (ZyntraGame.skinFile) and where friends' skins go, `<nickname>.png`. */
    private final File mSkin;
    public final File skinsDir;

    private FriendsHub(Context context) {
        mPrefs = context.getSharedPreferences("zyntra_friends", Context.MODE_PRIVATE);
        mSkin = ZyntraGame.skinFile(context);
        skinsDir = new File(context.getFilesDir(), "friend-skins");
        String saved = mPrefs.getString("code", null);
        if (saved == null) {
            saved = newCode();
            mPrefs.edit().putString("code", saved).apply();
        }
        code = saved;
        try {
            JSONArray list = new JSONArray(mPrefs.getString("friends", "[]"));
            for (int i = 0; i < list.length(); i++) {
                JSONObject f = list.getJSONObject(i);
                mFriends.add(new Friend(f.getString("code"), f.optString("name")));
            }
            JSONArray invites = new JSONArray(mPrefs.getString("invites", "[]"));
            for (int i = 0; i < invites.length(); i++) mInvites.add(invites.getString(i));
        } catch (Exception ignored) {
        }
    }

    /** A new friend code: 100 random bits in Crockford base32, grouped like on the PC. */
    static String newCode() {
        final String alphabet = "0123456789ABCDEFGHJKMNPQRSTVWXYZ";
        SecureRandom random = new SecureRandom();
        StringBuilder out = new StringBuilder("ZYN");
        for (int i = 0; i < 20; i++) {
            if (i % 5 == 0) out.append('-');
            out.append(alphabet.charAt(random.nextInt(32)));
        }
        return out.toString();
    }

    /** A pasted code in its canonical form, or null if it can't be a friend code. */
    public static String parseCode(String input) {
        StringBuilder clean = new StringBuilder();
        for (char c : input.toCharArray()) {
            if (c < 128 && Character.isLetterOrDigit(c)) clean.append(Character.toUpperCase(c));
        }
        String s = clean.toString();
        if (!s.startsWith("ZYN") || s.length() != 23) return null;
        String body = s.substring(3);
        return "ZYN-" + body.substring(0, 5) + "-" + body.substring(5, 10) + "-" + body.substring(10, 15) + "-" + body.substring(15, 20);
    }

    private static String topic(String code) {
        return "zyntra" + code.replace("-", "").toLowerCase(Locale.ROOT);
    }

    /** This player's skin for friends: {"slim":bool,"png":"<base64>"}. */
    private static String skinTopic(String code) {
        return "zyntraskin" + code.replace("-", "").toLowerCase(Locale.ROOT);
    }

    /** The skin as friends get it, or null without one (or too big for ntfy.sh's text). */
    private String skinMessage() {
        try {
            if (!mSkin.exists()) return null;
            android.graphics.Bitmap b = android.graphics.BitmapFactory.decodeFile(mSkin.getAbsolutePath());
            if (b == null || b.getWidth() != 64 || (b.getHeight() != 64 && b.getHeight() != 32)) return null;
            java.io.ByteArrayOutputStream png = new java.io.ByteArrayOutputStream();
            b.compress(android.graphics.Bitmap.CompressFormat.PNG, 100, png);
            boolean slim = net.kdt.pojavlaunch.prefs.LauncherPreferences.DEFAULT_PREF.getBoolean(ZyntraGame.SKIN_SLIM, false);
            String message = new JSONObject().put("slim", slim)
                    .put("png", android.util.Base64.encodeToString(png.toByteArray(), android.util.Base64.NO_WRAP)).toString();
            return message.length() <= SKIN_MAX ? message : null;
        } catch (Exception e) {
            return null;
        }
    }

    /** Friends' latest skins into skinsDir, named by their nickname (as friends.rs on the PC). */
    private void pollSkins() throws Exception {
        List<Friend> list = friends();
        if (list.isEmpty()) return;
        StringBuilder topics = new StringBuilder();
        for (Friend f : list) {
            if (topics.length() > 0) topics.append(',');
            topics.append(skinTopic(f.code));
        }
        Map<String, JSONObject> latest = new HashMap<>();
        for (JSONObject line : get(topics + "/json?poll=1&since=12h")) {
            JSONObject was = latest.get(line.optString("topic"));
            if (was == null || was.optLong("time") <= line.optLong("time")) latest.put(line.optString("topic"), line);
        }
        skinsDir.mkdirs();
        for (Friend f : list) {
            JSONObject line = latest.get(skinTopic(f.code));
            if (line == null || f.name == null || !f.name.matches("[A-Za-z0-9_]+")) continue;
            try {
                JSONObject skin = new JSONObject(line.optString("message"));
                byte[] png = android.util.Base64.decode(skin.getString("png"), android.util.Base64.DEFAULT);
                android.graphics.Bitmap b = android.graphics.BitmapFactory.decodeByteArray(png, 0, png.length);
                if (b == null || b.getWidth() != 64 || (b.getHeight() != 64 && b.getHeight() != 32)) continue;
                java.nio.file.Files.write(new File(skinsDir, f.name + ".png").toPath(), png);
                File slim = new File(skinsDir, f.name + ".slim");
                if (skin.optBoolean("slim")) java.nio.file.Files.write(slim.toPath(), new byte[0]);
                else slim.delete();
            } catch (Exception ignored) {
            }
        }
    }

    private static String inviteTopic(String code) {
        return "zyntrainv" + code.replace("-", "").toLowerCase(Locale.ROOT);
    }

    private static long now() {
        return System.currentTimeMillis() / 1000;
    }

    // ---- what the launcher tells about itself ----

    public void setMe(String name, String game, String gameId) {
        mName = name == null ? "" : name;
        mGame = game == null ? "" : game;
        mGameId = gameId == null ? "" : gameId;
    }

    public void setHosting(String address, String world, JSONArray players, int max, java.util.List<String> allowed) {
        mAddress = address;
        if (world != null) mWorld = world;
        if (players != null) mPlayers = players;
        mMaxPlayers = max;
        mAllowed = allowed == null ? new JSONArray() : new JSONArray(allowed);
        if (address == null) {
            mWorld = "";
            mPlayers = new JSONArray();
        }
    }

    public String myName() {
        return mName;
    }

    public String gameId() {
        return mGameId;
    }

    private JSONObject presence() throws Exception {
        JSONObject me = new JSONObject();
        me.put("name", mName);
        me.put("offline", false);
        me.put("playing", false);
        me.put("game", mGame);
        me.put("game_id", mGameId);
        me.put("horizon", ZyntraHome.horizonSelected());
        me.put("fine", ZyntraHome.horizonSelected() && ZyntraFine.selected());
        me.put("mods", new JSONArray());
        me.put("native", new JSONArray());
        me.put("face", "");
        if (mAddress != null) {
            me.put("address", mAddress);
            // Friends on Stealth VPN join this address directly.
            String direct = ZyntraServer.directAddress();
            if (direct != null) me.put("direct", direct);
            // A phone's server is a Java one: guests join with this version.
            // A Horizon server takes Horizon guests (and Java 26.3); a Java one, its version.
            me.put("horizon", ZyntraServer.horizon());
            me.put("fine", false);
            me.put("game", ZyntraServer.horizon() ? "Horizon 26.3" : ZyntraServer.version());
            me.put("game_id", ZyntraServer.horizon() ? "" : ZyntraServer.version());
            me.put("mods", ZyntraServer.mods());
        }
        me.put("world", mWorld);
        me.put("players", mPlayers);
        me.put("max_players", mMaxPlayers);
        me.put("allowed", mAllowed);
        me.put("phone", true);
        return me;
    }

    // ---- friends list ----

    public synchronized List<Friend> friends() {
        return new ArrayList<>(mFriends);
    }

    /** Adds a friend by code; returns an error to show, or null. */
    public String add(String input) {
        String c = parseCode(input);
        if (c == null) return "Код выглядит так: ZYN-XXXXX-XXXXX-XXXXX-XXXXX";
        if (c.equals(code)) return "Это твой собственный код";
        synchronized (this) {
            for (Friend f : mFriends) if (f.code.equals(c)) return null;
            mFriends.add(new Friend(c, ""));
            // The friend adds this player back by itself: no need to swap codes both ways.
            mInvites.add(c);
            save();
        }
        mRefresh = true;
        return null;
    }

    public void remove(String friendCode) {
        synchronized (this) {
            for (int i = 0; i < mFriends.size(); i++) {
                if (mFriends.get(i).code.equals(friendCode)) mFriends.remove(i--);
            }
            mSeen.remove(friendCode);
            save();
        }
        notifyListener();
    }

    private synchronized void save() {
        try {
            JSONArray list = new JSONArray();
            for (Friend f : mFriends) list.put(new JSONObject().put("code", f.code).put("name", f.name == null ? "" : f.name));
            mPrefs.edit().putString("friends", list.toString()).putString("invites", new JSONArray(mInvites).toString()).apply();
        } catch (Exception ignored) {
        }
    }

    public synchronized Status status(String friendCode) {
        Object[] seen = mSeen.get(friendCode);
        if (seen == null) return null;
        JSONObject p = (JSONObject) seen[0];
        long time = (Long) seen[1];
        return new Status(p, !p.optBoolean("offline") && now() - time < STALE_SECS);
    }

    public String error() {
        return mError;
    }

    /** Runs on the main thread whenever statuses change; null to stop. */
    public void setListener(Runnable listener) {
        mListener = listener;
    }

    public void refresh() {
        mRefresh = true;
    }

    private void notifyListener() {
        Runnable l = mListener;
        if (l != null) mMain.post(l);
    }

    // ---- the network loop ----

    public synchronized void start() {
        if (mStarted) return;
        mStarted = true;
        Thread thread = new Thread(this::loop, "ZyntraFriends");
        thread.setDaemon(true);
        thread.start();
    }

    private void loop() {
        String sent = null, skinSent = null;
        long sentAt = 0, polledAt = 0, invitesAt = 0, skinSentAt = 0, skinsAt = 0;
        while (true) {
            try {
                // «I added you» to friends added on this phone.
                List<String> pending;
                synchronized (this) {
                    pending = new ArrayList<>(mInvites);
                }
                for (String to : pending) {
                    post(inviteTopic(to), code);
                    synchronized (this) {
                        mInvites.remove(to);
                        save();
                    }
                }
                String me = mName.isEmpty() ? null : presence().toString();
                long t = System.currentTimeMillis();
                if (me != null && (!me.equals(sent) || t - sentAt >= REPEAT_MS)) {
                    post(topic(code), me);
                    sent = me;
                    sentAt = t;
                }
                String skin = skinMessage();
                if (skin != null && (!skin.equals(skinSent) || t - skinSentAt >= SKIN_REPEAT_MS)) {
                    skinSent = skin;
                    skinSentAt = t;
                    post(skinTopic(code), skin);
                }
                if (t - skinsAt >= SKIN_POLL_MS && !mSeen.isEmpty()) {
                    skinsAt = t;
                    pollSkins();
                }
                if (t - invitesAt >= INVITE_POLL_MS) {
                    invitesAt = t;
                    pollInvites();
                }
                if (mRefresh || t - polledAt >= POLL_MS) {
                    mRefresh = false;
                    polledAt = t;
                    poll();
                    notifyListener();
                }
                mError = null;
            } catch (Exception e) {
                mError = "Нет связи со списком друзей: " + e.getMessage();
                notifyListener();
                try {
                    Thread.sleep(10000);
                } catch (InterruptedException ignored) {
                }
            }
            try {
                Thread.sleep(1000);
            } catch (InterruptedException ignored) {
            }
        }
    }

    private static void post(String topic, String body) throws Exception {
        HttpURLConnection c = (HttpURLConnection) new URL(NTFY + "/" + topic).openConnection();
        c.setConnectTimeout(15000);
        c.setReadTimeout(15000);
        c.setRequestMethod("POST");
        c.setDoOutput(true);
        try (OutputStream out = c.getOutputStream()) {
            out.write(body.getBytes(StandardCharsets.UTF_8));
        }
        int status = c.getResponseCode();
        c.disconnect();
        if (status >= 300) throw new Exception("ntfy.sh " + status);
    }

    private static List<JSONObject> get(String path) throws Exception {
        HttpURLConnection c = (HttpURLConnection) new URL(NTFY + "/" + path).openConnection();
        c.setConnectTimeout(15000);
        c.setReadTimeout(15000);
        List<JSONObject> lines = new ArrayList<>();
        try (BufferedReader in = new BufferedReader(new InputStreamReader(c.getInputStream(), StandardCharsets.UTF_8))) {
            String line;
            while ((line = in.readLine()) != null) {
                try {
                    JSONObject o = new JSONObject(line);
                    if ("message".equals(o.optString("event"))) lines.add(o);
                } catch (Exception ignored) {
                }
            }
        } finally {
            c.disconnect();
        }
        return lines;
    }

    private void poll() throws Exception {
        List<Friend> list = friends();
        if (list.isEmpty()) return;
        StringBuilder topics = new StringBuilder();
        for (Friend f : list) {
            if (topics.length() > 0) topics.append(',');
            topics.append(topic(f.code));
        }
        List<JSONObject> lines = get(topics + "/json?poll=1&since=" + STALE_SECS + "s");
        boolean renamed = false;
        synchronized (this) {
            for (JSONObject line : lines) {
                for (Friend f : mFriends) {
                    if (!topic(f.code).equals(line.optString("topic"))) continue;
                    JSONObject p;
                    try {
                        p = new JSONObject(line.optString("message"));
                    } catch (Exception e) {
                        continue;
                    }
                    long time = line.optLong("time");
                    Object[] seen = mSeen.get(f.code);
                    if (seen == null || (Long) seen[1] <= time) mSeen.put(f.code, new Object[]{p, time});
                    String name = p.optString("name");
                    if (!name.isEmpty() && !name.equals(f.name)) {
                        f.name = name;
                        renamed = true;
                    }
                }
            }
            if (renamed) save();
        }
    }

    /** Players who added this one by its code become its friends too. */
    private void pollInvites() throws Exception {
        boolean added = false;
        for (JSONObject line : get(inviteTopic(code) + "/json?poll=1&since=12h")) {
            String c = parseCode(line.optString("message"));
            if (c == null || c.equals(code)) continue;
            synchronized (this) {
                boolean known = false;
                for (Friend f : mFriends) known |= f.code.equals(c);
                if (!known) {
                    mFriends.add(new Friend(c, ""));
                    added = true;
                }
            }
        }
        if (added) {
            save();
            mRefresh = true;
        }
    }
}
