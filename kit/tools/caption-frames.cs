// Draws the animated pop-up captions for make-short.mjs and make-full-video.mjs (CapCut's ffmpeg has no text
// filters): each caption (1-3 words) pops in with a quick overshoot and fade, the words are white uppercase
// with a thick black outline, and a rounded box slides from word to word as each one is spoken.
//
//   caption-frames.exe <timings .tsv> <folder for PNG frames, or - for raw BGRA frames on stdout>
//                      <seconds> <fps> <font file> <hide captions that start before (s)>
//                      <width> <height> <text size px> <box color>
//
// Timings (written by video-common.mjs from make-word-captions --json): a "G<TAB>start<TAB>end" line per caption,
// each followed by a "W<TAB>start<TAB>text" line per word. PNG mode writes 00000.png, 00001.png, ... and
// hard-links frames that repeat; raw mode writes every frame, for piping straight into ffmpeg.
// video-common.mjs builds this with the .NET Framework compiler (csc.exe) whenever this file changes.

using System;
using System.Collections.Generic;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Drawing.Imaging;
using System.Drawing.Text;
using System.Globalization;
using System.IO;
using System.Runtime.InteropServices;

public static class CaptionFrames
{
    const double POP = 0.18, FADE_IN = 0.08, FADE_OUT = 0.12, SLIDE = 0.12, LEAD = 0.03;

    [DllImport("kernel32.dll", CharSet = CharSet.Unicode, SetLastError = true)]
    static extern bool CreateHardLink(string newFile, string existingFile, IntPtr security);

    class Layout { public GraphicsPath[] Paths; public RectangleF[] Boxes; public float Pen; }

    static double Clamp(double x) { return x < 0 ? 0 : (x > 1 ? 1 : x); }
    static double EaseOutBack(double x) { double c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.Pow(x - 1, 3) + c1 * Math.Pow(x - 1, 2); }
    static double EaseInOut(double x) { return x < 0.5 ? 4 * x * x * x : 1 - Math.Pow(-2 * x + 2, 3) / 2; }

    static GraphicsPath RoundRect(RectangleF r, float rad)
    {
        var p = new GraphicsPath(); float d = rad * 2;
        p.AddArc(r.X, r.Y, d, d, 180, 90); p.AddArc(r.Right - d, r.Y, d, d, 270, 90);
        p.AddArc(r.Right - d, r.Bottom - d, d, d, 0, 90); p.AddArc(r.X, r.Bottom - d, d, d, 90, 90);
        p.CloseFigure(); return p;
    }

    static Layout Build(List<string> words, FontFamily fam, FontStyle style, float size, int W, int H)
    {
        int c = words.Count;
        var paths = new GraphicsPath[c];
        var widths = new float[c]; var lefts = new float[c];
        for (int i = 0; i < c; i++)
        {
            paths[i] = new GraphicsPath();
            paths[i].AddString(words[i].ToUpperInvariant(), fam, (int)style, size, new PointF(0, 0), StringFormat.GenericTypographic);
            RectangleF b = paths[i].GetBounds(); widths[i] = b.Width; lefts[i] = b.Left;
        }
        float gap = size * 0.38f, total = gap * (c - 1);
        for (int i = 0; i < c; i++) total += widths[i];
        float fit = Math.Min(1f, (W - 130) / total);
        var m = new Matrix(); float x = 0;
        for (int i = 0; i < c; i++) { m.Reset(); m.Translate(x - lefts[i], 0); paths[i].Transform(m); x += widths[i] + gap; }
        RectangleF u = paths[0].GetBounds();
        for (int i = 1; i < c; i++) u = RectangleF.Union(u, paths[i].GetBounds());
        m.Reset(); m.Translate(W / 2f, H / 2f); m.Scale(fit, fit); m.Translate(-(u.Left + u.Width / 2), -(u.Top + u.Height / 2));
        for (int i = 0; i < c; i++) paths[i].Transform(m);
        RectangleF line = paths[0].GetBounds();
        for (int i = 1; i < c; i++) line = RectangleF.Union(line, paths[i].GetBounds());
        float s = size * fit, padX = s * 0.22f, padY = s * 0.17f;
        var boxes = new RectangleF[c];
        for (int i = 0; i < c; i++)
        {
            RectangleF b = paths[i].GetBounds();
            boxes[i] = new RectangleF(b.Left - padX, line.Top - padY, b.Width + 2 * padX, line.Height + 2 * padY);
        }
        var L = new Layout(); L.Paths = paths; L.Boxes = boxes; L.Pen = s * 0.15f; return L;
    }

    static void Draw(Graphics g, Layout L, int k, double q, float scale, Color boxColor, int W, int H)
    {
        GraphicsState st = g.Save();
        g.TranslateTransform(W / 2f, H / 2f); g.ScaleTransform(scale, scale); g.TranslateTransform(-W / 2f, -H / 2f);
        RectangleF b = L.Boxes[k], a = k > 0 ? L.Boxes[k - 1] : b; float t = (float)q;
        var r = new RectangleF(a.X + (b.X - a.X) * t, a.Y + (b.Y - a.Y) * t, a.Width + (b.Width - a.Width) * t, a.Height + (b.Height - a.Height) * t);
        float rad = r.Height * 0.24f;
        using (var sh = RoundRect(new RectangleF(r.X + 4, r.Y + 7, r.Width, r.Height), rad))
        using (var sb = new SolidBrush(Color.FromArgb(95, 0, 0, 0))) g.FillPath(sb, sh);
        using (var box = RoundRect(r, rad))
        using (var bb = new SolidBrush(boxColor)) g.FillPath(bb, box);
        using (var shadow = new SolidBrush(Color.FromArgb(110, 0, 0, 0)))
        using (var pen = new Pen(Color.Black, L.Pen))
        {
            pen.LineJoin = LineJoin.Round;
            foreach (GraphicsPath p in L.Paths) { g.TranslateTransform(3, 6); g.FillPath(shadow, p); g.TranslateTransform(-3, -6); }
            foreach (GraphicsPath p in L.Paths) { g.DrawPath(pen, p); g.FillPath(Brushes.White, p); }
        }
        g.Restore(st);
    }

    // Copies the bitmap into buf (BGRA, straight alpha) with its alpha scaled by `alpha`.
    static void Snapshot(Bitmap bmp, double alpha, byte[] buf)
    {
        var rect = new Rectangle(0, 0, bmp.Width, bmp.Height);
        BitmapData d = bmp.LockBits(rect, ImageLockMode.ReadOnly, PixelFormat.Format32bppArgb);
        Marshal.Copy(d.Scan0, buf, 0, buf.Length);
        bmp.UnlockBits(d);
        if (alpha < 0.999)
        {
            int a = (int)Math.Round(alpha * 256);
            for (int i = 3; i < buf.Length; i += 4) buf[i] = (byte)((buf[i] * a) >> 8);
        }
    }

    public static int Main(string[] a)
    {
        if (a.Length < 10)
        {
            Console.Error.WriteLine("usage: caption-frames.exe <timings.tsv> <png folder or -> <seconds> <fps> <font> <skip before s> <width> <height> <text px> <box color>");
            return 1;
        }
        CultureInfo inv = CultureInfo.InvariantCulture;
        var gStart = new List<double>(); var gEnd = new List<double>(); var words = new List<List<string>>(); var wStart = new List<List<double>>();
        foreach (string line in File.ReadAllLines(a[0], System.Text.Encoding.UTF8))
        {
            string[] p = line.Split('\t');
            if (p[0] == "G") { gStart.Add(double.Parse(p[1], inv)); gEnd.Add(double.Parse(p[2], inv)); words.Add(new List<string>()); wStart.Add(new List<double>()); }
            else if (p[0] == "W") { wStart[wStart.Count - 1].Add(double.Parse(p[1], inv)); words[words.Count - 1].Add(p[2]); }
        }
        bool raw = a[1] == "-";
        double duration = double.Parse(a[2], inv), fps = double.Parse(a[3], inv), skipBefore = double.Parse(a[5], inv);
        int W = int.Parse(a[6], inv), H = int.Parse(a[7], inv);
        float size = float.Parse(a[8], inv);
        Color boxColor = ColorTranslator.FromHtml(a[9]);

        var pfc = new PrivateFontCollection(); pfc.AddFontFile(a[4]);
        FontFamily fam = pfc.Families[0];
        FontStyle style = fam.IsStyleAvailable(FontStyle.Regular) ? FontStyle.Regular : FontStyle.Bold;
        int nG = gStart.Count;
        var layouts = new Layout[nG];
        for (int g = 0; g < nG; g++) layouts[g] = Build(words[g], fam, style, size, W, H);

        if (!raw) Directory.CreateDirectory(a[1]);
        Stream stdout = raw ? Console.OpenStandardOutput() : null;
        var buf = new byte[W * H * 4];
        int frames = (int)Math.Ceiling(duration * fps - 1e-9), drawn = 0, gi = 0;
        string prevKey = null, prevFile = null;
        try
        {
            using (var bmp = new Bitmap(W, H, PixelFormat.Format32bppArgb))
            using (var gr = Graphics.FromImage(bmp))
            {
                gr.SmoothingMode = SmoothingMode.AntiAlias; gr.PixelOffsetMode = PixelOffsetMode.HighQuality;
                gr.CompositingQuality = CompositingQuality.HighQuality;
                for (int f = 0; f < frames; f++)
                {
                    double t = f / fps;
                    while (gi + 1 < nG && gStart[gi + 1] <= t) gi++;
                    int vg = (nG > 0 && gStart[gi] <= t && t < gEnd[gi] && gStart[gi] >= skipBefore - 1e-6) ? gi : -1;
                    string key = "blank"; double scale = 1, alpha = 1, q = 1; int k = 0;
                    if (vg >= 0)
                    {
                        double since = t - gStart[vg];
                        scale = 0.72 + 0.28 * EaseOutBack(Clamp(since / POP));
                        alpha = Clamp(since / FADE_IN);
                        bool continuous = vg + 1 < nG && gStart[vg + 1] - gEnd[vg] < 0.05;
                        if (!continuous) alpha *= Clamp((gEnd[vg] - t) / FADE_OUT);
                        List<double> ws = wStart[vg];
                        for (int i = 0; i < ws.Count; i++) if (ws[i] - LEAD <= t) k = i;
                        q = k == 0 ? 1 : EaseInOut(Clamp((t - (ws[k] - LEAD)) / SLIDE));
                        key = vg + "|" + k + "|" + Math.Round(q * 200) + "|" + Math.Round(scale * 500) + "|" + Math.Round(alpha * 100);
                    }
                    if (key != prevKey)
                    {
                        gr.Clear(Color.Transparent);
                        if (vg >= 0) Draw(gr, layouts[vg], k, q, (float)scale, boxColor, W, H);
                        Snapshot(bmp, alpha, buf);
                        drawn++;
                    }
                    if (raw) stdout.Write(buf, 0, buf.Length);
                    else
                    {
                        string file = Path.Combine(a[1], f.ToString("D5") + ".png");
                        if (key == prevKey && CreateHardLink(file, prevFile, IntPtr.Zero)) { }
                        else if (key == prevKey) File.Copy(prevFile, file, true);
                        else
                        {
                            GCHandle h = GCHandle.Alloc(buf, GCHandleType.Pinned);
                            try { using (var png = new Bitmap(W, H, W * 4, PixelFormat.Format32bppArgb, h.AddrOfPinnedObject())) png.Save(file, ImageFormat.Png); }
                            finally { h.Free(); }
                        }
                        prevFile = file;
                    }
                    prevKey = key;
                }
            }
        }
        catch (IOException)
        {
            // ffmpeg closed the pipe (it had all the frames it needed).
        }
        if (raw) stdout.Flush();
        Console.Error.WriteLine(frames + " caption frames (" + drawn + " drawn), font " + fam.Name);
        return 0;
    }
}
