package cz.skolnipartak.prototyp;

final class SmartReview {
  static final int[] INTERVAL = {0, 1, 3, 7, 14, 30};

  static final class State {
    final int stage, last, due;
    final boolean failed;

    State(int stage, int last, int due, boolean failed) {
      this.stage = stage;
      this.last = last;
      this.due = due;
      this.failed = failed;
    }
  }

  static State empty() {
    return new State(0, -1, 0, false);
  }

  static State answer(State s, int day, boolean ok) {
    if (day < s.last) return s; // clock rollback does not advance review
    if (!ok) return new State(0, day, day + 1, true);
    if (day == s.last) return s; // same-day correction does not prove retention
    if (s.last < 0 || day >= s.due) {
      int stage = Math.min(5, s.stage + 1);
      return new State(stage, day, day + INTERVAL[stage], false);
    }
    return new State(s.stage, day, s.due, s.failed); // early correct: no acceleration
  }

  // 0=unseen, 1=learning/review, 2=last evaluated day included an error, 3=mastered and not due.
  static int status(State s, boolean seen, int today) {
    return !seen ? 0 : s.failed ? 2 : s.stage >= 5 && today < s.due ? 3 : 1;
  }

  static final class Item {
    final int index, level;
    final State state;
    final boolean seen;
    final long attempts;

    Item(int index, int level, State state, boolean seen, long attempts) {
      this.index = index;
      this.level = level;
      this.state = state;
      this.seen = seen;
      this.attempts = attempts;
    }
  }

  static java.util.ArrayList<Item> pick(java.util.List<Item> bin, int count, int today) {
    java.util.ArrayList<Item> fresh = new java.util.ArrayList<>(),
        due = new java.util.ArrayList<>(),
        early = new java.util.ArrayList<>(),
        out = new java.util.ArrayList<>();
    long attempts = 0;
    for (Item x : bin) {
      attempts += x.attempts;
      if (!x.seen) fresh.add(x);
      else if (today >= x.state.due) due.add(x);
      else early.add(x);
    }
    java.util.Collections.sort(
        due,
        (a, b) -> {
          int c = Boolean.compare(b.state.failed, a.state.failed);
          if (c != 0) return c;
          c = Integer.compare(a.state.due, b.state.due);
          return c != 0 ? c : Integer.compare(a.state.last, b.state.last);
        });
    java.util.Collections.sort(
        early,
        (a, b) -> {
          int c = Integer.compare(a.state.last, b.state.last);
          return c != 0 ? c : Integer.compare(a.state.due, b.state.due);
        });
    // Alternate due/new, reserving room for both. One-slot quotas alternate by completed attempts.
    boolean newTurn = count == 1 ? (attempts & 1L) == 0 : true;
    int f = 0, d = 0, e = 0;
    while (out.size() < count) {
      if (f < fresh.size() && d < due.size()) {
        out.add(newTurn ? fresh.get(f++) : due.get(d++));
        newTurn = !newTurn;
      } else if (d < due.size()) out.add(due.get(d++));
      else if (f < fresh.size()) out.add(fresh.get(f++));
      else if (e < early.size()) out.add(early.get(e++));
      else break;
    }
    return out;
  }

  static int[] quotas(int cap, int target, int[] available) {
    int[] weight =
        target == 1 ? new int[] {6, 3, 1} : target == 2 ? new int[] {2, 6, 2} : new int[] {1, 3, 6};
    int[] out = new int[3], rest = new int[3];
    int sum = 0;
    for (int i = 0; i < 3; i++) {
      out[i] = cap * weight[i] / 10;
      rest[i] = cap * weight[i] % 10;
      sum += out[i];
    }
    while (sum < cap) {
      int k = 0;
      for (int i = 1; i < 3; i++) if (rest[i] > rest[k]) k = i;
      out[k]++;
      rest[k] = -1;
      sum++;
    }
    for (int i = 0; i < 3; i++) out[i] = Math.min(out[i], available[i]);
    // Always include every available level when capacity permits.
    for (int i = 0; i < 3; i++)
      if (available[i] > 0 && out[i] == 0 && cap >= 3) {
        int used = out[0] + out[1] + out[2];
        if (used >= cap) {
          int donor = -1;
          for (int j = 0; j < 3; j++)
            if (out[j] > 1 && (donor < 0 || out[j] > out[donor])) donor = j;
          if (donor < 0) continue;
          out[donor]--;
        }
        out[i]++;
      }
    sum = out[0] + out[1] + out[2];
    while (sum < cap) {
      int best = -1;
      for (int i = 0; i < 3; i++)
        if (out[i] < available[i]
            && (best < 0 || Math.abs(i + 1 - target) < Math.abs(best + 1 - target))) best = i;
      if (best < 0) break;
      out[best]++;
      sum++;
    }
    return out;
  }
}
