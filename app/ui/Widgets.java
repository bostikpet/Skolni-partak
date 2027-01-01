package cz.skolnipartak.prototyp;

import android.widget.*;

final class Widgets {
  final android.content.Context context;

  Widgets(android.content.Context context) {
    this.context = context;
  }

  static final int PAPER = 0xfffaf3e6,
      INK = 0xff142b24,
      RUST = 0xff103f27, // primary action, historical name retained
      LINE = 0xffded8cb,
      PEACH = 0xffebdfca,
      BLUE = 0xffdbe8e4,
      SAND = 0xffe6edcf,
      CARD = 0xfffffbf4;

  private final java.util.Map<String,android.graphics.Bitmap> pictures =
      new java.util.HashMap<>();
  android.graphics.Bitmap art(String id) {
    if (id == null || !id.matches("school|ces|mat|ang|dej|fyz|pri|zem|inf|vo")) return null;
    if (pictures.containsKey(id)) return pictures.get(id);
    try (java.io.InputStream in = context.getAssets().open("design/" + id + ".webp")) {
      android.graphics.Bitmap image = android.graphics.BitmapFactory.decodeStream(in);
      if (image != null) pictures.put(id, image);
      return image;
    } catch (java.io.IOException missing) { return null; }
  }

  int dp(int n) {
    return Math.round(n * context.getResources().getDisplayMetrics().density);
  }

  android.graphics.drawable.GradientDrawable surface(int color, int border) {
    android.graphics.drawable.GradientDrawable bg =
        new android.graphics.drawable.GradientDrawable();
    bg.setColor(color);
    bg.setCornerRadius(dp(13));
    if (border != 0) bg.setStroke(dp(1), border);
    return bg;
  }

  TextView type(String label, int size, boolean heading, int color) {
    TextView t = new TextView(context);
    t.setText(label);
    t.setTextColor(color);
    t.setTextSize(size);
    t.setTypeface(
        android.graphics.Typeface.create(heading ? "sans-serif" : "sans-serif", heading ? 1 : 0));
    t.setGravity(android.view.Gravity.CENTER_VERTICAL);
    return t;
  }

  LinearLayout row() {
    LinearLayout l = new LinearLayout(context);
    l.setGravity(android.view.Gravity.CENTER_VERTICAL);
    return l;
  }

  LinearLayout.LayoutParams fill() {
    return new LinearLayout.LayoutParams(0, -2, 1);
  }

  void block(LinearLayout parent, android.view.View v) {
    LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(-1, -2);
    lp.bottomMargin = dp(8);
    parent.addView(v, lp);
  }

  android.widget.ProgressBar meter(LinearLayout parent, int percent) {
    android.widget.ProgressBar bar =
        new android.widget.ProgressBar(context, null, android.R.attr.progressBarStyleHorizontal);
    bar.setProgressTintList(android.content.res.ColorStateList.valueOf(RUST));
    bar.setProgress(percent);
    parent.addView(bar, new LinearLayout.LayoutParams(-1, dp(9)));
    return bar;
  }

  android.graphics.drawable.Drawable badge(String mark, int color) {
    android.graphics.Bitmap bitmap =
        android.graphics.Bitmap.createBitmap(
            dp(30), dp(30), android.graphics.Bitmap.Config.ARGB_8888);
    android.graphics.Canvas c = new android.graphics.Canvas(bitmap);
    android.graphics.Paint p = new android.graphics.Paint(1);
    p.setColor(SAND);
    c.drawCircle(dp(15), dp(15), dp(15), p);
    p.setColor(color);
    p.setTextSize(dp(16));
    p.setTextAlign(android.graphics.Paint.Align.CENTER);
    c.drawText(mark, dp(15), dp(21), p);
    return new android.graphics.drawable.BitmapDrawable(context.getResources(), bitmap);
  }
}
