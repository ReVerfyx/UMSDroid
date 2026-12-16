// SPDX-License-Identifier: GPL-3.0-or-later

package dev.reverfyx.umsdroid;

import android.graphics.Canvas;
import android.graphics.Paint;
import android.graphics.Path;

/**
 * UMSDroid's own boot emblem: a white phone outline with a green U inside it. It fades
 * and rises in, the U brightens, then it breathes while iOS is not there yet. The same
 * picture is the launcher icon (tools/gen_logo.py, ic_launcher_*.xml) and the website's
 * logo; it replaces iDroid's Android robot and apple.
 *
 * The picture is a function of the time alone and is drawn in its own units: WIDTH wide,
 * its middle at x = 0, y growing downwards.
 */
final class BootAnimation {
    /** Seconds after which the emblem has told its story; from then on it only idles. */
    static final float INTRO = 4.3f;
    /** The emblem's width and how far it reaches above and below the origin. */
    static final float WIDTH = 232, TOP = -150, BOTTOM = 74;

    private static final int WHITE = 0xFFF5F5F7, GREEN = 0xFF3DDC84;
    private static final float FRAME_LEFT = -84, FRAME_TOP = -142, FRAME_RIGHT = 84, FRAME_BOTTOM = 42,
            FRAME_RADIUS = 26, FRAME_WIDTH = 12, U_WIDTH = 16;

    private final Paint frame = new Paint(Paint.ANTI_ALIAS_FLAG);
    private final Paint mark = new Paint(Paint.ANTI_ALIAS_FLAG);
    private final Path outline = new Path(), u = new Path();

    BootAnimation() {
        frame.setColor(WHITE);
        frame.setStyle(Paint.Style.STROKE);
        frame.setStrokeWidth(FRAME_WIDTH);
        frame.setStrokeCap(Paint.Cap.ROUND);
        frame.setStrokeJoin(Paint.Join.ROUND);
        mark.setColor(GREEN);
        mark.setStyle(Paint.Style.STROKE);
        mark.setStrokeWidth(U_WIDTH);
        mark.setStrokeCap(Paint.Cap.ROUND);
        mark.setStrokeJoin(Paint.Join.ROUND);
        outline.addRoundRect(FRAME_LEFT, FRAME_TOP, FRAME_RIGHT, FRAME_BOTTOM, FRAME_RADIUS, FRAME_RADIUS,
                Path.Direction.CW);
        u.moveTo(-34, -96);
        u.lineTo(-34, -48);
        u.cubicTo(-34, -10, 34, -10, 34, -48);
        u.lineTo(34, -96);
    }

    /** Draws the emblem at `t` seconds, its origin at (cx, cy), `unit` pixels to a unit. */
    void draw(Canvas c, float cx, float cy, float unit, float t) {
        float in = cubicOut(seg(t, 0, 0.7f));
        if (in <= 0) return;
        float breathe = 1 + (t > 1.3f ? 0.012f * sin(TAU * (t - 1.3f) / 2.8f) : 0);
        float scale = (0.86f + 0.14f * in) * breathe;
        c.save();
        c.translate(cx, cy);
        c.scale(unit * scale, unit * scale);
        frame.setAlpha(Math.round(255 * in));
        c.drawPath(outline, frame);
        float uIn = smooth(seg(t, 0.35f, 1.25f));
        if (uIn > 0) {
            float pulse = 0.82f + 0.18f * (0.5f + 0.5f * sin(TAU * Math.max(0, t - 1.25f) / 2.8f));
            mark.setAlpha(Math.round(255 * uIn * pulse));
            c.drawPath(u, mark);
        }
        c.restore();
    }

    // ---- arithmetic ----

    private static final float TAU = (float) (2 * Math.PI);

    private static float sin(float a) {
        return (float) Math.sin(a);
    }

    /** How far `t` is through [from, to], from 0 to 1. */
    private static float seg(float t, float from, float to) {
        return Math.max(0, Math.min(1, (t - from) / (to - from)));
    }

    private static float smooth(float u) {
        return u * u * (3 - 2 * u);
    }

    private static float cubicOut(float u) {
        return 1 - (1 - u) * (1 - u) * (1 - u);
    }
}
