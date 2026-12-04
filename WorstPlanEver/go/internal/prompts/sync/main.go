package main

import (
	"fmt"
	"os"
	"path/filepath"
)

func main() {
	srcDir := filepath.Join("..", "..", "..", "prompts")
	dstDir := "assets"
	if err := os.MkdirAll(dstDir, 0o755); err != nil {
		fmt.Fprintf(os.Stderr, "error creating %s: %v\n", dstDir, err)
		os.Exit(1)
	}
	for _, name := range []string{"persona-core.md", "terraform-auditor.xml"} {
		src := filepath.Join(srcDir, name)
		data, err := os.ReadFile(src)
		if err != nil {
			fmt.Fprintf(os.Stderr, "error reading %s: %v\n", src, err)
			os.Exit(1)
		}
		dst := filepath.Join(dstDir, name)
		if err := os.WriteFile(dst, data, 0o644); err != nil {
			fmt.Fprintf(os.Stderr, "error writing %s: %v\n", dst, err)
			os.Exit(1)
		}
	}
}
