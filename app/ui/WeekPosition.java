package cz.skolnipartak.prototyp;

import java.io.File;

final class WeekPosition {
  final File dir;
  final int index;
  final float zoom, x, y;

  WeekPosition(File file, int page, float factor, float left, float top) {
    dir = file;
    index = page;
    zoom = factor;
    x = left;
    y = top;
  }
}
