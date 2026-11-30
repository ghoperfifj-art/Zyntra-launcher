package net.kdt.pojavlaunch.zyntra;

import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.Service;
import android.content.Intent;
import android.content.pm.ServiceInfo;
import android.os.Build;
import android.os.IBinder;

import com.oracle.dalvik.VMLauncher;

import net.kdt.pojavlaunch.Logger;
import net.kdt.pojavlaunch.multirt.MultiRTUtils;
import net.kdt.pojavlaunch.multirt.Runtime;
import net.kdt.pojavlaunch.utils.JREUtils;

import java.io.File;
import java.util.ArrayList;
import java.util.List;

/**
 * The friends' server on this phone: Mojang's server.jar on the launcher's Java, in a process of
 * its own (:server), so the game can run beside it, kept alive as a foreground service. It ends
 * with the server, and the server ends with «stop» over RCON (ZyntraServer).
 */
public class ServerService extends Service {
    public static final String DIR = "dir", RUNTIME = "runtime", RAM = "ram";
    public static final String HORIZON = "horizon", RESOURCES = "resources", TOKEN = "token";
    /** The Horizon engine's console, for the launcher: 127.0.0.1 only, a token on each line. */
    public static final int CONSOLE = 25592;
    private static volatile boolean sStarted;

    @Override
    public IBinder onBind(Intent intent) {
        return null;
    }

    @Override
    public int onStartCommand(Intent intent, int flags, int startId) {
        NotificationManager nm = getSystemService(NotificationManager.class);
        if (Build.VERSION.SDK_INT >= 26) nm.createNotificationChannel(new NotificationChannel("zyntra_server", "Сервер Zyntra", NotificationManager.IMPORTANCE_LOW));
        Notification n = new Notification.Builder(this, "zyntra_server")
                .setContentTitle("Сервер для друзей открыт")
                .setContentText("Zyntra: закрыть можно на странице «Друзья»")
                .setSmallIcon(android.R.drawable.stat_sys_upload)
                .setOngoing(true).build();
        if (Build.VERSION.SDK_INT >= 29) startForeground(7, n, ServiceInfo.FOREGROUND_SERVICE_TYPE_DATA_SYNC);
        else startForeground(7, n);
        if (intent == null || sStarted) return START_NOT_STICKY;
        sStarted = true;
        String dir = intent.getStringExtra(DIR);
        String runtimeName = intent.getStringExtra(RUNTIME);
        int ram = intent.getIntExtra(RAM, 1024);
        if (intent.getBooleanExtra(HORIZON, false)) {
            String resources = intent.getStringExtra(RESOURCES);
            String token = intent.getStringExtra(TOKEN);
            new Thread(() -> runHorizon(dir, resources, token), "ZyntraServer").start();
            return START_NOT_STICKY;
        }
        new Thread(() -> run(dir, runtimeName, ram), "ZyntraServer").start();
        return START_NOT_STICKY;
    }

    private volatile String mLastList = "";

    /** Horizon's own server: the game headless (`horizon-client --dedicated`, built for Android
     *  as libhorizon_engine.so so the system lets it run), as horizon-server starts it on the PC. */
    private void runHorizon(String dir, String resources, String token) {
        try {
            String engine = getApplicationInfo().nativeLibraryDir + "/libhorizon_engine.so";
            ProcessBuilder pb = new ProcessBuilder(engine, "--resources", resources, "--dedicated", "--nogui")
                    .directory(new File(dir)).redirectErrorStream(true);
            pb.environment().put("HORIZON_NO_AUDIO", "1");
            pb.environment().put("HORIZON_HOME", dir);
            pb.environment().put("HOME", dir);
            Process p = pb.start();
            java.io.OutputStream stdin = p.getOutputStream();
            new Thread(() -> {
                try (java.io.BufferedReader r = new java.io.BufferedReader(new java.io.InputStreamReader(p.getInputStream()));
                     java.io.FileWriter log = new java.io.FileWriter(new File(dir, "console.log"))) {
                    String line;
                    while ((line = r.readLine()) != null) {
                        if (line.contains("players online")) mLastList = line;
                        android.util.Log.i("ZyntraServer", line);
                        log.write(line + "\n");
                        log.flush();
                    }
                } catch (Exception ignored) {
                }
            }).start();
            java.net.ServerSocket console = new java.net.ServerSocket(CONSOLE, 8, java.net.InetAddress.getByName("127.0.0.1"));
            Thread commands = new Thread(() -> {
                while (!console.isClosed()) {
                    try (java.net.Socket s = console.accept()) {
                        java.io.BufferedReader in = new java.io.BufferedReader(new java.io.InputStreamReader(s.getInputStream()));
                        String line = in.readLine();
                        if (line == null || !line.startsWith(token + " ")) continue;
                        String cmd = line.substring(token.length() + 1);
                        synchronized (stdin) {
                            stdin.write((cmd + "\n").getBytes());
                            stdin.flush();
                        }
                        Thread.sleep(500);
                        s.getOutputStream().write((mLastList + "\n").getBytes());
                    } catch (Exception ignored) {
                    }
                }
            });
            commands.setDaemon(true);
            commands.start();
            int code = p.waitFor();
            console.close();
            Logger.appendToLog("Zyntra Horizon server exit code: " + code);
            android.util.Log.i("ZyntraServer", "exit code " + code);
        } catch (Throwable t) {
            android.util.Log.e("ZyntraServer", "start failed", t);
            try {
                java.nio.file.Files.write(new File(dir, "zyntra-error.txt").toPath(), String.valueOf(t).getBytes());
            } catch (Exception ignored) {
            }
        }
        stopForeground(true);
        stopSelf();
        android.os.Process.killProcess(android.os.Process.myPid());
    }

    private void run(String dir, String runtimeName, int ram) {
        int code = -1;
        try {
            Runtime runtime = MultiRTUtils.forceReread(runtimeName);
            String home = MultiRTUtils.getRuntimeHome(runtime.name).getAbsolutePath();
            JREUtils.relocateLibPath(runtime, home);
            JREUtils.setJavaEnvironment(null, home);
            JREUtils.initJavaRuntime(home);
            JREUtils.initializeHooks();
            JREUtils.chdir(dir);
            List<String> args = new ArrayList<>();
            args.add("java");
            args.add("-Xms256M");
            args.add("-Xmx" + ram + "M");
            args.add("-Djava.awt.headless=true");
            args.add("-Djava.io.tmpdir=" + getCacheDir().getAbsolutePath());
            args.add("-jar");
            args.add(new File(dir, "server.jar").getAbsolutePath());
            args.add("nogui");
            code = VMLauncher.launchJVM(args.toArray(new String[0]));
        } catch (Throwable t) {
            android.util.Log.e("ZyntraServer", "start failed", t);
            try {
                java.nio.file.Files.write(new File(dir, "zyntra-error.txt").toPath(), String.valueOf(t).getBytes());
            } catch (Exception ignored) {
            }
        }
        Logger.appendToLog("Zyntra server exit code: " + code);
        stopForeground(true);
        stopSelf();
        // The JVM can't start twice in one process: this one ends with it.
        android.os.Process.killProcess(android.os.Process.myPid());
    }
}
