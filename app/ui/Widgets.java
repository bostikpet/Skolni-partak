package cz.skolnipartak.prototyp;

import android.widget.*;

final class Widgets {
  final android.content.Context context;

  Widgets(android.content.Context context) {
    this.context = context;
  }

  static final int PAPER = 0xfffff7ed,
      INK = 0xff162740,
      RUST = 0xff993e16,
      LINE = 0xffdfcebb,
      PEACH = 0xffffe5ce,
      BLUE = 0xffe6ecf1,
      SAND = 0xfffaebd9;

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
        android.graphics.Typeface.create(heading ? "serif" : "sans-serif-medium", heading ? 1 : 0));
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
