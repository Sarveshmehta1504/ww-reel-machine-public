assert name in btn.inner_text()
txt=Path('lines.txt').read_text().strip().replace('\n\n',' ')
box=p.locator(web.EDITOR).first
box.click()
p.keyboard.press('Meta+a')
p.keyboard.insert_text(txt)
p.wait_for_timeout(1400)
print(box.inner_text()[:440],flush=True)
print(btn.inner_text(),flush=True)
