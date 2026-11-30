package net.kdt.pojavlaunch.zyntra;

import java.io.DataInputStream;
import java.io.OutputStream;
import java.net.InetSocketAddress;
import java.net.Socket;
import java.nio.ByteBuffer;
import java.nio.ByteOrder;
import java.nio.charset.StandardCharsets;

/** Minecraft's remote console on this phone (127.0.0.1): the server's commands without its
 *  standard input, which the server process has none of. */
public final class Rcon {
    private Rcon() {
    }

    /** Runs one command; returns its answer, or null when the server doesn't answer. */
    public static String run(int port, String password, String command) {
        try (Socket s = new Socket()) {
            s.connect(new InetSocketAddress("127.0.0.1", port), 3000);
            s.setSoTimeout(5000);
            OutputStream out = s.getOutputStream();
            DataInputStream in = new DataInputStream(s.getInputStream());
            write(out, 1, 3, password);
            if (read(in)[0] == -1) return null; // wrong password
            write(out, 2, 2, command);
            return new String(readBody(in), StandardCharsets.UTF_8);
        } catch (Exception e) {
            return null;
        }
    }

    private static void write(OutputStream out, int id, int type, String body) throws Exception {
        byte[] b = body.getBytes(StandardCharsets.UTF_8);
        ByteBuffer buf = ByteBuffer.allocate(14 + b.length).order(ByteOrder.LITTLE_ENDIAN);
        buf.putInt(10 + b.length).putInt(id).putInt(type).put(b).put((byte) 0).put((byte) 0);
        out.write(buf.array());
        out.flush();
    }

    private static int[] read(DataInputStream in) throws Exception {
        byte[] head = new byte[12];
        in.readFully(head);
        ByteBuffer h = ByteBuffer.wrap(head).order(ByteOrder.LITTLE_ENDIAN);
        int length = h.getInt(), id = h.getInt();
        in.readFully(new byte[length - 8]);
        return new int[]{id};
    }

    private static byte[] readBody(DataInputStream in) throws Exception {
        byte[] head = new byte[12];
        in.readFully(head);
        int length = ByteBuffer.wrap(head).order(ByteOrder.LITTLE_ENDIAN).getInt();
        byte[] rest = new byte[length - 8];
        in.readFully(rest);
        byte[] body = new byte[Math.max(0, rest.length - 2)];
        System.arraycopy(rest, 0, body, 0, body.length);
        return body;
    }
}
