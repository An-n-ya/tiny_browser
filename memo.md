## 中文字体问题
因为uv使用的是虚拟环境下的python,它只会扫描沙盒环境中的字体，因此看不到系统fonts
解决方案： `uv run --python /usr/bin/python3 main.py https://browser.engineering/examples/xiyouji.html`
