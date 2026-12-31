package cz.skolnipartak.prototyp;

import java.util.*;
import java.util.function.Function;

/** Resolve explicit independent assignments without discarding successful parts. */
final class PlanTopics {
    static final class Result<T> {
        final List<T> targets;
        final List<String> unresolved;
        Result(List<T> targets,List<String> unresolved) {
            this.targets=Collections.unmodifiableList(targets);
            this.unresolved=Collections.unmodifiableList(unresolved);
        }
    }

    static <T> Result<T> collect(String raw,Function<String,List<T>> resolver,Function<T,String> key) {
        Map<String,T> targets=new LinkedHashMap<>();
        List<String> unresolved=new ArrayList<>();
        // Commas, slashes, dashes, and plus signs may be part of a single
        // assignment (e.g. 3A + B or a page range). Only strong separators split.
        for(String item:(raw==null?"":raw).split("[;\\r\\n]+")){
            String part=item.trim();
            if(part.isEmpty())continue;
            List<T> found=resolver.apply(part);
            if(found.isEmpty())unresolved.add(part);
            else for(T target:found)targets.putIfAbsent(key.apply(target),target);
        }
        return new Result<>(new ArrayList<>(targets.values()),unresolved);
    }
}
