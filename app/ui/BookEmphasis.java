package cz.skolnipartak.prototyp;

final class BookEmphasis {
  static boolean word(int cp) {
    int t = Character.getType(cp);
    return Character.isLetterOrDigit(cp)
        || t == Character.NON_SPACING_MARK
        || t == Character.COMBINING_SPACING_MARK
        || t == Character.ENCLOSING_MARK
        || t == Character.CONNECTOR_PUNCTUATION
        || t == Character.OTHER_NUMBER
        || t == Character.LETTER_NUMBER;
  }

  static java.util.ArrayList<int[]> ranges(String text, String term) {
    java.util.ArrayList<int[]> out = new java.util.ArrayList<>();
    if (term == null || term.trim().isEmpty() || term.length() > 150) return out;
    int n = term.length();
    for (int i = 0; i + n <= text.length(); ) {
      int end = i + n;
      if (text.regionMatches(true, i, term, 0, n)
          && (i == 0 || !word(text.codePointBefore(i)))
          && (end == text.length() || !word(text.codePointAt(end)))) {
        out.add(new int[] {i, end});
        i = end;
      } else i += Character.charCount(text.codePointAt(i));
    }
    return out;
  }
}
