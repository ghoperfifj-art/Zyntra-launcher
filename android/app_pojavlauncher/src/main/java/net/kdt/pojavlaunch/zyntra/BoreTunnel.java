package net.kdt.pojavlaunch.zyntra;

import org.json.JSONObject;

import java.io.ByteArrayOutputStream;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.InetSocketAddress;
import java.net.Socket;
import java.nio.charset.StandardCharsets;

/**
 * The tunnel of Zyntra for PC (src/tunnel.rs) in Java: a client of the bore protocol on bore.pub,
 * so friends reach a server on this phone from anywhere. Frames are JSON ended by a zero byte on
 * port 7835; `Hello` gets a public port, each visitor comes as `Connection(id)` and is answered by
 * a new stream saying `Accept(id)`. A dropped link is tried again for about a minute, asking for
 * the same port.
 */
public final class BoreTunnel {
    public interface Listener {
        void moved(String address);

        void closed(String reason);
    }

    private static final String HOST = "bore.pub";
    private static final int CONTROL = 7835;
    private final int mLocalPort;
    private final Listener mListener;
    private volatile boolean mClosed;
    private volatile Socket mControl;
    private int mPort;

    private BoreTunnel(int localPort, Listener listener) {
        mLocalPort = localPort;
        mListener = listener;
    }

    /** Opens the tunnel; blocks until bore.pub gives a port. */
    public static BoreTunnel open(int localPort, Listener listener) throws Exception {
        BoreTunnel t = new BoreTunnel(localPort, listener);
        t.mPort = t.hello(0);
        Thread thread = new Thread(t::loop, "ZyntraTunnel");
        thread.setDaemon(true);
        thread.start();
        return t;
    }

    public String address() {
        return HOST + ":" + mPort;
    }

    public void close() {
        mClosed = true;
        try {
            if (mControl != null) mControl.close();
        } catch (Exception ignored) {
        }
    }

    private static Socket connect(String host, int port) throws Exception {
        Socket s = new Socket();
        s.connect(new InetSocketAddress(host, port), 20000);
        s.setTcpNoDelay(true);
        return s;
    }

    private static void send(Socket s, JSONObject message) throws Exception {
        OutputStream out = s.getOutputStream();
        out.write(message.toString().getBytes(StandardCharsets.UTF_8));
        out.write(0);
        out.flush();
    }

    private static String receive(InputStream in) throws Exception {
        ByteArrayOutputStream frame = new ByteArrayOutputStream();
        int b;
        while ((b = in.read()) != 0) {
            if (b < 0) throw new Exception("соединение закрыто");
            frame.write(b);
            if (frame.size() > 256) throw new Exception("неверный ответ туннеля");
        }
        return frame.toString("UTF-8");
    }

    /** The control connection: asks for `port` (0: any free one), returns the port given. */
    private int hello(int port) throws Exception {
        Socket s = connect(HOST, CONTROL);
        s.setSoTimeout(20000);
        send(s, new JSONObject().put("Hello", port));
        String answer = receive(s.getInputStream());
        JSONObject o = new JSONObject(answer);
        if (!o.has("Hello")) {
            s.close();
            throw new Exception("bore.pub не выдал порт: " + answer);
        }
        mControl = s;
        return o.getInt("Hello");
    }

    private void loop() {
        String reason;
        while (true) {
            try {
                InputStream in = mControl.getInputStream();
                while (true) {
                    String m = receive(in);
                    if (m.startsWith("{") && m.contains("Connection")) {
                        String id = new JSONObject(m).getString("Connection");
                        new Thread(() -> forward(id), "ZyntraVisitor").start();
                    } else if (m.contains("Error")) {
                        throw new Exception("bore.pub: " + m);
                    }
                    // "Heartbeat" keeps the link; nothing to do.
                }
            } catch (Exception e) {
                reason = e.getMessage();
            }
            if (mClosed) return;
            boolean back = false;
            for (int i = 0; i < 12 && !mClosed; i++) {
                try {
                    Thread.sleep(5000);
                    int given = hello(mPort);
                    if (given != mPort) {
                        mPort = given;
                        mListener.moved(address());
                    }
                    back = true;
                    break;
                } catch (Exception ignored) {
                }
            }
            if (mClosed) return;
            if (!back) {
                mListener.closed(reason);
                return;
            }
        }
    }

    /** One visitor, carried between bore.pub and the local server until either side closes. */
    private void forward(String id) {
        try (Socket remote = connect(HOST, CONTROL); Socket local = connect("127.0.0.1", mLocalPort)) {
            send(remote, new JSONObject().put("Accept", id));
            Thread up = new Thread(() -> pipe(remote, local));
            up.start();
            pipe(local, remote);
            up.join();
        } catch (Exception ignored) {
        }
    }

    private static void pipe(Socket from, Socket to) {
        try {
            InputStream in = from.getInputStream();
            OutputStream out = to.getOutputStream();
            byte[] buf = new byte[32768];
            int n;
            while ((n = in.read(buf)) > 0) {
                out.write(buf, 0, n);
                out.flush();
            }
        } catch (Exception ignored) {
        }
        try {
            from.shutdownInput();
            to.shutdownOutput();
        } catch (Exception ignored) {
        }
    }
}
