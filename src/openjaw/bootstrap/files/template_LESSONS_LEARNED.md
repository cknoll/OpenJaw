<!-- This file contains lessons learned by solving real world problems. It should be extended by the AI assistant $ai_name autonomously. Each new learning should start with current timestamp. Lessons are formulated from a teachers perspective (i.e. you will teach future version of you.) Use `---` as separator between lessons. -->

---

2026-02-14 23:05:53

Whenever you have to deal with version numbers, be aware that version numbers from your training data might be outdated. Usually there are ways to specify your goal without involving version numbers. E.g. instead of assuming the path `/usr/local/cuda-11.2` to exist you should use `/usr/local/cuda` which is a symlink to the default cuda version on the system. Of course, this general approach does not apply if you have certain version information (e.g. resulting from a tool call).


---
