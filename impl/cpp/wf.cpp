// Word frequency: C++17 implementation of SPEC.md.
// Build: g++ -O2 -std=c++17 -Wall -Wextra -o impl/cpp/wf impl/cpp/wf.cpp
#include <algorithm>
#include <cstdio>
#include <fstream>
#include <iterator>
#include <map>
#include <string>
#include <utility>
#include <vector>

namespace {

constexpr int kDefaultTop = 20;
constexpr unsigned kReplacement = 0xFFFD;  // invalid UTF-8 decodes to a separator
constexpr unsigned kLatinFirst = 0xC0;
constexpr unsigned kLatinLast = 0xFF;
constexpr unsigned kLatinUpperLast = 0xDE;
constexpr unsigned kMultiplication = 0xD7;
constexpr unsigned kDivision = 0xF7;
constexpr unsigned kCaseOffset = 0x20;

using Row = std::pair<std::string, long>;

bool isTokenChar(unsigned cp) {
    if ((cp >= '0' && cp <= '9') || (cp >= 'A' && cp <= 'Z') || (cp >= 'a' && cp <= 'z')) {
        return true;
    }
    return cp >= kLatinFirst && cp <= kLatinLast && cp != kMultiplication && cp != kDivision;
}

unsigned toLower(unsigned cp) {
    if (cp >= 'A' && cp <= 'Z') {
        return cp + kCaseOffset;
    }
    if (cp >= kLatinFirst && cp <= kLatinUpperLast && cp != kMultiplication) {
        return cp + kCaseOffset;
    }
    return cp;
}

// Token characters are at most U+00FF, so two bytes is enough.
void appendUtf8(std::string &out, unsigned cp) {
    if (cp < 0x80) {
        out.push_back(static_cast<char>(cp));
        return;
    }
    out.push_back(static_cast<char>(0xC0 | (cp >> 6)));
    out.push_back(static_cast<char>(0x80 | (cp & 0x3F)));
}

// Decodes one code point at data[pos] and advances pos. Malformed input yields kReplacement.
unsigned nextCodePoint(const std::string &data, std::size_t &pos) {
    const auto lead = static_cast<unsigned char>(data[pos]);
    std::size_t length = 1;
    unsigned cp = lead;
    if (lead >= 0xF0 && lead <= 0xF7) {
        length = 4;
        cp = lead & 0x07;
    } else if (lead >= 0xE0) {
        length = lead >= 0xF0 ? 4 : 3;
        cp = lead & 0x0F;
    } else if (lead >= 0xC0) {
        length = 2;
        cp = lead & 0x1F;
    } else if (lead >= 0x80) {
        pos += 1;
        return kReplacement;
    }

    if (length == 1) {
        pos += 1;
        return cp;
    }
    if (pos + length > data.size()) {
        pos = data.size();
        return kReplacement;
    }
    for (std::size_t k = 1; k < length; ++k) {
        const auto continuation = static_cast<unsigned char>(data[pos + k]);
        if ((continuation & 0xC0) != 0x80) {
            pos += k;
            return kReplacement;
        }
        cp = (cp << 6) | (continuation & 0x3F);
    }
    pos += length;
    return cp;
}

std::map<std::string, long> countTokens(const std::string &data) {
    std::map<std::string, long> counts;
    std::string current;
    std::size_t pos = 0;
    while (pos < data.size()) {
        const unsigned cp = nextCodePoint(data, pos);
        if (isTokenChar(cp)) {
            appendUtf8(current, toLower(cp));
        } else if (!current.empty()) {
            ++counts[current];
            current.clear();
        }
    }
    if (!current.empty()) {
        ++counts[current];
    }
    return counts;
}

std::vector<Row> sortedRows(const std::map<std::string, long> &counts) {
    std::vector<Row> rows(counts.begin(), counts.end());
    std::sort(rows.begin(), rows.end(), [](const Row &a, const Row &b) {
        if (a.second != b.second) {
            return a.second > b.second;
        }
        return a.first < b.first;  // byte order == code point order for valid UTF-8
    });
    return rows;
}

bool parseTop(const char *raw, long &top) {
    if (raw[0] == '\0') {
        return false;
    }
    top = 0;
    for (const char *p = raw; *p != '\0'; ++p) {
        if (*p < '0' || *p > '9') {
            return false;
        }
        top = top * 10 + (*p - '0');
    }
    return true;
}

int usage() {
    std::fputs("usage: wf FILE [N]\n", stderr);
    return 2;
}

bool readFile(const char *path, std::string &data) {
    std::ifstream in(path, std::ios::binary);
    if (!in) {
        return false;
    }
    data.assign(std::istreambuf_iterator<char>(in), std::istreambuf_iterator<char>());
    return true;
}

}  // namespace

int main(int argc, char *argv[]) {
    if (argc != 2 && argc != 3) {
        return usage();
    }

    long top = kDefaultTop;
    if (argc == 3 && !parseTop(argv[2], top)) {
        return usage();
    }

    std::string data;
    if (!readFile(argv[1], data)) {
        std::fprintf(stderr, "error: cannot open %s\n", argv[1]);
        return 1;
    }

    const std::vector<Row> rows = sortedRows(countTokens(data));
    const std::size_t limit =
        (top == 0) ? rows.size() : std::min<std::size_t>(rows.size(), static_cast<std::size_t>(top));

    std::string out;
    for (std::size_t i = 0; i < limit; ++i) {
        out += std::to_string(rows[i].second);
        out += '\t';
        out += rows[i].first;
        out += '\n';
    }
    std::fwrite(out.data(), 1, out.size(), stdout);
    return 0;
}
