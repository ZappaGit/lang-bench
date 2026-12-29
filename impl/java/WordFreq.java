import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.InvalidPathException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Comparator;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.OptionalInt;

/** Java implementation of SPEC.md (word frequency). */
public final class WordFreq {

    private static final int DEFAULT_TOP = 20;

    // Token characters per SPEC.md: ASCII alphanumerics plus U+00C0–U+00FF except × (D7) and ÷ (F7).
    private static final int LATIN1_FIRST = 0xC0;
    private static final int LATIN1_LAST = 0xFF;
    private static final int LATIN1_UPPER_LAST = 0xDE;
    private static final int MULTIPLICATION_SIGN = 0xD7;
    private static final int DIVISION_SIGN = 0xF7;
    private static final int CASE_OFFSET = 0x20;

    private record TokenCount(String token, int count) {}

    private WordFreq() {}

    public static void main(String[] args) {
        System.exit(run(args));
    }

    static int run(String[] args) {
        if (args.length < 1 || args.length > 2) {
            return usage();
        }

        int top = DEFAULT_TOP;
        if (args.length == 2) {
            OptionalInt parsed = parseTop(args[1]);
            if (parsed.isEmpty()) {
                return usage();
            }
            top = parsed.getAsInt();
        }

        String text;
        try {
            text = new String(Files.readAllBytes(Path.of(args[0])), StandardCharsets.UTF_8);
        } catch (IOException | InvalidPathException e) {
            System.err.println("error: cannot open " + args[0]);
            return 1;
        }

        byte[] output = formatRows(countTokens(text), top).getBytes(StandardCharsets.UTF_8);
        System.out.write(output, 0, output.length);
        System.out.flush();
        return 0;
    }

    private static int usage() {
        System.err.println("usage: WordFreq FILE [N]");
        return 2;
    }

    private static OptionalInt parseTop(String raw) {
        if (!raw.matches("[0-9]+")) {
            return OptionalInt.empty();
        }
        try {
            return OptionalInt.of(Integer.parseInt(raw));
        } catch (NumberFormatException tooLarge) {
            // Beyond int range means "more rows than exist", so print all of them (0).
            return OptionalInt.of(0);
        }
    }

    /** Returns (token, count) pairs sorted by count descending, then token ascending. */
    static List<TokenCount> countTokens(String text) {
        Map<String, Integer> counts = new HashMap<>();
        StringBuilder token = new StringBuilder();
        for (int codePoint : text.codePoints().toArray()) {
            if (isTokenChar(codePoint)) {
                token.appendCodePoint(toLower(codePoint));
            } else {
                flush(token, counts);
            }
        }
        flush(token, counts);

        return counts.entrySet().stream()
                .map(entry -> new TokenCount(entry.getKey(), entry.getValue()))
                .sorted(Comparator.comparingInt(TokenCount::count).reversed()
                        .thenComparing(TokenCount::token))
                .toList();
    }

    private static void flush(StringBuilder token, Map<String, Integer> counts) {
        if (token.isEmpty()) {
            return;
        }
        counts.merge(token.toString(), 1, Integer::sum);
        token.setLength(0);
    }

    private static boolean isTokenChar(int codePoint) {
        boolean asciiAlphanumeric = (codePoint >= '0' && codePoint <= '9')
                || (codePoint >= 'A' && codePoint <= 'Z')
                || (codePoint >= 'a' && codePoint <= 'z');
        boolean latin1Letter = codePoint >= LATIN1_FIRST && codePoint <= LATIN1_LAST
                && codePoint != MULTIPLICATION_SIGN && codePoint != DIVISION_SIGN;
        return asciiAlphanumeric || latin1Letter;
    }

    private static int toLower(int codePoint) {
        boolean upperAscii = codePoint >= 'A' && codePoint <= 'Z';
        boolean upperLatin1 = codePoint >= LATIN1_FIRST && codePoint <= LATIN1_UPPER_LAST
                && codePoint != MULTIPLICATION_SIGN;
        return upperAscii || upperLatin1 ? codePoint + CASE_OFFSET : codePoint;
    }

    /** Renders rows as 'count<TAB>token<LF>' lines. top == 0 means all rows. */
    static String formatRows(List<TokenCount> rows, int top) {
        List<TokenCount> selected = top == 0 ? rows : rows.subList(0, Math.min(top, rows.size()));
        StringBuilder out = new StringBuilder();
        for (TokenCount row : selected) {
            out.append(row.count()).append('\t').append(row.token()).append('\n');
        }
        return out.toString();
    }
}
