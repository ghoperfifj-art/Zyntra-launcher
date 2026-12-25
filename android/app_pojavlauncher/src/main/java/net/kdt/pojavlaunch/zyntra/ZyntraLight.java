package net.kdt.pojavlaunch.zyntra;

import android.content.Context;

import java.io.File;
import java.util.Collections;

/** Zyntra Light, the shader pack made for Horizon (mods-src/zyntra_light), as hz_mods::set_light on
 *  the PC: a folder in shaderpacks/, picked in horizon-graphics.txt. */
final class ZyntraLight {
    /** The folder, which is also the name Horizon saves as the picked pack. */
    private static final String NAME = "Zyntra Light";
    /** Packed by build.gradle. */
    private static final String ZIP = "zyntra_light.zip";
    private static final String MANIFEST = "horizon-shaders.toml";

    private ZyntraLight() {
    }

    private static File dir(Context ctx) {
        return new File(ctx.getFilesDir(), "shaderpacks/" + NAME);
    }

    private static File settings(Context ctx) {
        return new File(ctx.getFilesDir(), "horizon-graphics.txt");
    }

    static boolean isOn(Context ctx) {
        return new File(dir(ctx), MANIFEST).exists()
                && ("\n" + ZyntraBeasts.text(settings(ctx)) + "\n").replace("\r", "").contains("\npickedShaderPack:" + NAME + "\n");
    }

    static void setOn(Context ctx, boolean on) throws Exception {
        if (on) unpack(ctx);
        ZyntraFine.setKeys(settings(ctx), Collections.singletonMap("pickedShaderPack", on ? NAME : ""));
    }

    /** Before Horizon starts: the pack as this launcher carries it. */
    static void update(Context ctx) throws Exception {
        if (dir(ctx).exists()) unpack(ctx);
    }

    private static void unpack(Context ctx) throws Exception {
        if (!ZyntraBeasts.current(ctx, ZIP, MANIFEST, dir(ctx))) ZyntraBeasts.unpack(ctx, ZIP, dir(ctx));
    }
}
