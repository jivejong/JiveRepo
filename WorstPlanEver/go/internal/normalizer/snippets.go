package normalizer

import (
	"fmt"
	"os"
	"path/filepath"
	"strings"
)

const (
	snippetContextLines = 3
	maxSnippetLines     = 25
)

func attachSnippets(targetDir string, findings []NormalizedFinding) {
	cache := make(map[string][]string)
	for i := range findings {
		findings[i].CodeSnippet = extractSnippet(targetDir, findings[i], cache)
	}
}

func extractSnippet(targetDir string, f NormalizedFinding, cache map[string][]string) string {
	if f.FilePath == "" || f.StartLine <= 0 {
		return ""
	}
	lines := readFileLines(targetDir, f.FilePath, cache)
	if len(lines) == 0 || f.StartLine > len(lines) {
		return ""
	}
	endLine := max(f.StartLine, f.EndLine)
	winStart := max(1, f.StartLine-snippetContextLines)
	winEnd := min(len(lines), endLine+snippetContextLines)
	if winEnd-winStart+1 > maxSnippetLines {
		winEnd = winStart + maxSnippetLines - 1
	}

	var b strings.Builder
	for ln := winStart; ln <= winEnd; ln++ {
		if ln > winStart {
			b.WriteByte('\n')
		}
		fmt.Fprintf(&b, "%d: %s", ln, lines[ln-1])
	}
	return b.String()
}

func readFileLines(targetDir, relPath string, cache map[string][]string) []string {
	if lines, ok := cache[relPath]; ok {
		return lines
	}
	raw, err := os.ReadFile(filepath.Join(targetDir, filepath.FromSlash(relPath)))
	if err != nil {
		cache[relPath] = nil
		return nil
	}
	text := strings.ReplaceAll(string(raw), "\r\n", "\n")
	lines := strings.Split(text, "\n")
	if len(lines) > 0 && lines[len(lines)-1] == "" {
		lines = lines[:len(lines)-1]
	}
	cache[relPath] = lines
	return lines
}
