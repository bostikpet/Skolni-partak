package cz.skolnipartak.prototyp;

import java.io.*;
import java.net.URL;
import javax.net.ssl.HttpsURLConnection;

final class PlanSource {
  static void fetchSchool(String url, OutputStream out, int limit) throws IOException {
    if (!School.INDEX.equals(url) && !School.LINK.matcher("href=\"" + url + "\"").matches())
      throw new IOException();
    HttpsURLConnection c = (HttpsURLConnection) new URL(url).openConnection();
    c.setInstanceFollowRedirects(false);
    c.setConnectTimeout(12000);
    c.setReadTimeout(15000);
    c.setUseCaches(false);
    try {
      if (c.getResponseCode() != 200 || c.getContentLength() > limit) throw new IOException();
      try (InputStream in = c.getInputStream()) {
        copyLimit(in, out, limit);
      }
    } finally {
      c.disconnect();
    }
  }

  static java.util.Map<String, String> schoolIndex() throws IOException {
    ByteArrayOutputStream buf = new ByteArrayOutputStream();
    fetchSchool(School.INDEX, buf, 1500000);
    java.util.Map<String, String> links = School.links(buf.toString("UTF-8"));
    if (links.isEmpty()) throw new IOException();
    return links;
  }

  static File inbox(android.content.Context c) {
    return new File(c.getNoBackupFilesDir(), "school-pending");
  }

  static boolean nearNow(String id) {
    java.util.Date now = new java.util.Date();
    return id.equals(Weekly.monday(now, 0)) || id.equals(Weekly.monday(now, 1));
  }

  static void copyLimit(InputStream in, OutputStream out, int max) throws IOException {
    byte[] buf = new byte[8192];
    int n, total = 0;
    while ((n = in.read(buf)) != -1) {
      total += n;
      if (total > max) throw new IOException("limit");
      out.write(buf, 0, n);
    }
  }

  @android.annotation.TargetApi(35)
  static String readPdf(File file) throws IOException {
    StringBuilder all = new StringBuilder();
    android.os.ParcelFileDescriptor fd =
        android.os.ParcelFileDescriptor.open(file, android.os.ParcelFileDescriptor.MODE_READ_ONLY);
    android.graphics.pdf.PdfRenderer renderer;
    try {
      renderer = new android.graphics.pdf.PdfRenderer(fd);
    } catch (Exception e) {
      fd.close();
      throw new IOException(e);
    }
    try (android.graphics.pdf.PdfRenderer r = renderer) {
      if (r.getPageCount() > 20) throw new IOException("pages");
      for (int p = 0; p < r.getPageCount(); p++)
        try (android.graphics.pdf.PdfRenderer.Page page = r.openPage(p)) {
          for (android.graphics.pdf.content.PdfPageTextContent content : page.getTextContents()) {
            String part = content.getText();
            if (part != null && !part.trim().isEmpty()) all.append(part).append('\n');
            if (all.length() > 200000) throw new IOException("text limit");
          }
        }
    }
    return all.toString().trim();
  }

  static String assessments(String raw) {
    return School.assessments(raw);
  }
}
