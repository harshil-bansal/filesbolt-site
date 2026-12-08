"""Make one simple page per popular job (filesbolt.com/merge-pdf/ etc.), using the About page's header and footer.
Run: python tools/build_tool_pages.py   (then build_seo.py adds them to the sitemap)."""
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TPL = (ROOT / "about" / "index.html").read_text(encoding="utf-8")
HEAD_END = TPL.index("<main")
FOOT_START = TPL.index("</main>") + len("</main>")

PAGES = {
    "merge-pdf": dict(
        title="Merge PDF files offline on Windows",
        h1="Merge PDFs into one file, without uploading them",
        desc="Combine PDFs, photos and Word files into one PDF on your own PC. Right-click, choose Merge, done. Free during launch.",
        intro="Select the files in File Explorer, right-click and choose <b>FilesBolt → Merge into one PDF</b>. "
              "The merged PDF appears next to your files in a second or two. Nothing is uploaded.",
        steps=["Select the PDFs, photos or Word files in File Explorer.", "Right-click and choose FilesBolt → Merge into one PDF.",
               "Find Merged.pdf in the same folder."],
        faq=[("Can I change the order?", "Yes. Open FilesBolt, add the files, drag them into the order you want and click Merge."),
             ("Can I merge photos and Word files too?", "Yes. Photos (JPG, PNG, HEIC and more) and Office files are turned into PDF pages as they're merged."),
             ("Is there a file size or page limit?", "No. Everything runs on your PC, so there's no upload limit.")]),
    "compress-pdf": dict(
        title="Compress PDF offline: smaller PDFs on your PC",
        h1="Make PDFs smaller, without uploading them",
        desc="Shrink PDFs and photos for email on your own PC. FilesBolt only saves a copy when it really is smaller.",
        intro="Right-click a PDF and choose <b>FilesBolt → Compress</b>. You get a smaller copy next to the original, and "
              "FilesBolt tells you when a file is already as small as it can be.",
        steps=["Right-click the PDF (or several) in File Explorer.", "Choose FilesBolt → Compress.",
               "The smaller copy is saved next to the original."],
        faq=[("Will the quality drop?", "Text stays sharp. Pictures inside the PDF are resized to what's needed on the page, and you can pick Balanced or Smallest in the app."),
             ("Why didn't my file get smaller?", "Some PDFs are already compact (mostly text). FilesBolt never gives you a bigger file."),
             ("Are my files uploaded?", "No. Compression happens on your computer.")]),
    "pdf-to-jpg": dict(
        title="PDF to JPG offline: turn PDF pages into pictures",
        h1="Turn PDF pages into JPG pictures on your PC",
        desc="Convert every page of a PDF to a JPG image, offline. Right-click, Convert to JPG.",
        intro="Right-click a PDF and choose <b>FilesBolt → Convert to JPG</b>. Each page becomes a sharp JPG in the same folder.",
        steps=["Right-click the PDF.", "Choose FilesBolt → Convert to JPG.", "One JPG per page appears next to the PDF."],
        faq=[("Can I get PNG instead?", "Yes. Open FilesBolt and choose PNG."),
             ("What about password-protected PDFs?", "FilesBolt asks for the password first.")]),
    "jpg-to-pdf": dict(
        title="JPG to PDF offline: photos (and HEIC) to PDF",
        h1="Turn photos into a PDF, without uploading them",
        desc="Convert JPG, PNG and iPhone HEIC photos to PDF on your PC. One PDF per photo, or all photos in one PDF.",
        intro="Select your photos, right-click and choose <b>FilesBolt → Convert to PDF</b> for one PDF per photo, or "
              "<b>Merge into one PDF</b> to put them all in one file. Phone photos are turned the right way up.",
        steps=["Select the photos in File Explorer.", "Right-click: FilesBolt → Convert to PDF (or Merge into one PDF).",
               "The PDF is saved next to the photos."],
        faq=[("Does it work with iPhone HEIC photos?", "Yes, HEIC and HEIF are supported, along with JPG, PNG, WEBP, TIFF and more."),
             ("Is there a limit on how many photos?", "No. Everything runs on your PC.")]),
    "resize-image": dict(
        title="Resize images for email: under 100 KB to 1 MB",
        h1="Make photos smaller for email, forms and uploads",
        desc="Resize photos on your PC to a size, or under 100 KB, 200 KB, 500 KB or 1 MB, for forms that limit file size.",
        intro="Right-click a photo and choose <b>FilesBolt → Resize for email (under 500 KB)</b>. In the app you can also pick "
              "Small, Medium or Large, or a file size limit such as under 100 KB, which many online forms ask for.",
        steps=["Right-click the photos.", "Choose FilesBolt → Resize for email (under 500 KB).",
               "A smaller copy is saved next to each photo; the original isn't changed."],
        faq=[("Can I resize to under 100 KB for a government form?", "Yes. In the app choose Resize images → Under 100 KB."),
             ("Will my phone photos be sideways?", "No. They're turned the right way up before resizing.")]),
    "sign-pdf": dict(
        title="Sign a PDF offline on Windows",
        h1="Sign and fill PDFs on your PC",
        desc="Add your signature, text, dates, check marks and stamps to a PDF, offline. Your signature is kept on your PC.",
        intro="Right-click a PDF and choose <b>FilesBolt → Edit and sign</b>. Draw or type your signature once, place it, add "
              "text or today's date, and save. A signed copy is saved next to the original.",
        steps=["Right-click the PDF and choose FilesBolt → Edit and sign.", "Add your signature, text, date or check marks.",
               "Click Save: an _edited copy appears next to the original."],
        faq=[("Is my signature uploaded?", "No. It's saved only on your PC so you can reuse it."),
             ("Can I white out or move things on the page?", "Yes: whiteout, and Select lets you move, copy, delete or crop part of a page.")]),
    "split-pdf": dict(
        title="Split PDF pages offline",
        h1="Split a PDF into pages, on your PC",
        desc="Save every page of a PDF as its own file, or pick the pages you need. Offline and private.",
        intro="Right-click a PDF and choose <b>FilesBolt → Split into pages</b> to save every page as its own PDF, or open "
              "FilesBolt to pick just the pages you want.",
        steps=["Right-click the PDF.", "Choose FilesBolt → Split into pages.", "The pages are saved in a new folder next to it."],
        faq=[("Can I pick only some pages?", "Yes. In the app choose Split pages and tick the pages you need."),
             ("Can I reorder or remove pages instead?", "Yes, use Organize pages.")]),
    "protect-pdf": dict(
        title="Password protect a PDF offline",
        h1="Add a password to a PDF, on your PC",
        desc="Lock a PDF with a password before you send it, or remove a password you know. Offline.",
        intro="Right-click a PDF and choose <b>FilesBolt → Protect with a password</b>. The protected copy needs the password to open.",
        steps=["Right-click the PDF.", "Choose FilesBolt → Protect with a password.", "Type the password; a protected copy is saved."],
        faq=[("Can I remove a password?", "Yes, if you know it: use Remove password in the app."),
             ("Is the password sent anywhere?", "No. It never leaves your PC.")]),
}

PAGES.update({
    "pdf-to-word": dict(
        title="PDF to Word offline on Windows",
        h1="Turn a PDF into an editable Word file, on your PC",
        desc="Convert PDF to Word (.docx) without uploading. Uses Microsoft Word when you have it for the best layout.",
        intro="Right-click a PDF and choose <b>FilesBolt → Convert PDF to Word</b>. With Microsoft Word installed you get its "
              "full-quality conversion; without it, FilesBolt makes a simpler .docx you can still edit.",
        steps=["Right-click the PDF.", "Choose FilesBolt → Convert PDF to Word.", "Open the .docx saved next to the PDF."],
        faq=[("Do I need Microsoft Word?", "No, but with Word 2013 or newer the layout is closer to the original."),
             ("What about scanned PDFs?", "Scans are pictures of text, so the text can't be edited yet.")]),
    "heic-to-jpg": dict(
        title="HEIC to JPG on Windows, offline",
        h1="Convert iPhone HEIC photos to JPG",
        desc="Turn iPhone HEIC photos into JPG on your Windows PC with a right-click. No upload, no app store codec needed.",
        intro="Select the HEIC photos, right-click and choose <b>FilesBolt → Convert to JPG</b>. JPG copies appear next to them, "
              "the right way up.",
        steps=["Select the .heic photos in File Explorer.", "Right-click: FilesBolt → Convert to JPG.", "The JPGs are saved next to the originals."],
        faq=[("Do I need to install a HEIC extension from Microsoft?", "No. FilesBolt reads HEIC by itself."),
             ("Can I make a PDF from HEIC photos?", "Yes: choose Convert to PDF or Merge into one PDF.")]),
    "rotate-pdf": dict(
        title="Rotate PDF pages offline",
        h1="Rotate a PDF or photo, on your PC",
        desc="Turn sideways PDF pages or photos the right way with a right-click. Offline.",
        intro="Right-click a PDF or photo and choose <b>FilesBolt → Rotate right</b>. To turn only some pages, open FilesBolt and "
              "use Organize pages.",
        steps=["Right-click the PDF or photo.", "Choose FilesBolt → Rotate right.", "A rotated copy is saved next to it."],
        faq=[("Can I rotate just one page?", "Yes, with Organize pages in the app.")]),
    "watermark-pdf": dict(
        title="Add a watermark to a PDF offline",
        h1="Add a watermark to a PDF, on your PC",
        desc="Stamp text like CONFIDENTIAL or DRAFT on every page of a PDF. Any text, colour and position. Offline.",
        intro="Open FilesBolt, add the PDF and choose <b>Watermark</b>. Type the text, pick the colour, size and position, and save.",
        steps=["Open FilesBolt and add the PDF.", "Choose Watermark and type your text.", "Save: a watermarked copy appears next to the original."],
        faq=[("Can I add page numbers too?", "Yes, with Page numbers.")]),
    "combine-excel": dict(
        title="Combine Excel files into one, offline",
        h1="Combine Excel and CSV files into one workbook",
        desc="Put several Excel or CSV files into one workbook, each as its own sheet or all rows stacked. On your PC.",
        intro="Select the files, right-click and choose <b>FilesBolt → Combine into one Excel file</b>. In the app you can choose "
              "one sheet per file, or all rows in one sheet.",
        steps=["Select the .xlsx or .csv files.", "Right-click: FilesBolt → Combine into one Excel file.", "Open Combined.xlsx in the same folder."],
        faq=[("Does it keep formatting?", "Values, formulas and basic formatting are kept."),
             ("Can I split a workbook into files?", "Yes: Split sheets saves each sheet as its own file.")]),
    "unlock-pdf": dict(
        title="Remove a PDF password offline",
        h1="Remove the password from a PDF you can open",
        desc="Save a copy of a password-protected PDF without the password, when you know it. On your PC.",
        intro="Open FilesBolt, add the PDF and choose <b>Remove password</b>. Type the current password and an unlocked copy is saved.",
        steps=["Open FilesBolt and add the PDF.", "Choose Remove password and type the current password.", "An unlocked copy is saved next to it."],
        faq=[("Can it unlock a PDF if I don't know the password?", "No. You need the correct password.")]),
})


# ---------------------------------------------------------------- "How it works" animation for each page
# Rows: (icon, name, type). sel = rows that get selected; item = which FilesBolt menu entry is picked
# (menus are the real right-click entries for that file type); add = new files that appear.
PDF_MENU = ["Merge into one PDF", "Compress", "Convert to JPG", "Split into pages", "Edit and sign"]
IMG_MENU = ["Merge into one PDF", "Convert to PDF", "Convert to JPG", "Compress", "Resize for email (under 500 KB)"]
D = lambda **k: k
DEMOS = {
    "merge-pdf": D(rows=[("pdf", "Invoice 1042.pdf", "PDF"), ("img", "Receipt photo.jpg", "JPG"), ("pdf", "Delivery note.pdf", "PDF"),
                         ("xls", "November orders.xlsx", "Excel")], menu=PDF_MENU,
                   scenes=[dict(sel=[0, 1, 2], item=0, add=[("pdf", "Merged_2026-12-07_1102.pdf", "PDF")],
                                title="Merged 3 files in 0.42 s", sub="Saved as Merged_2026-12-07_1102.pdf")]),
    "compress-pdf": D(rows=[("pdf", "Scanned contract.pdf", "PDF"), ("pdf", "Brochure.pdf", "PDF"), ("img", "Site photo.jpg", "JPG")], menu=PDF_MENU,
                      scenes=[dict(sel=[0], item=1, add=[("pdf", "Scanned contract_compressed.pdf", "PDF")],
                                   title="Compressed: 4.8 MB to 1.1 MB", sub="Saved next to the original")]),
    "pdf-to-jpg": D(rows=[("pdf", "Brochure.pdf", "PDF"), ("pdf", "Menu.pdf", "PDF"), ("img", "Logo.png", "PNG")], menu=PDF_MENU,
                    scenes=[dict(sel=[0], item=2, add=[("dir", "Brochure_pages", "Folder")],
                                 title="Converted 4 pages to JPG", sub="Saved in the Brochure_pages folder")]),
    "jpg-to-pdf": D(rows=[("pdf", "Application form.pdf", "PDF"), ("img", "ID front.jpg", "JPG"), ("img", "ID back.jpg", "JPG")], menu=IMG_MENU,
                    scenes=[dict(sel=[1, 2], item=1, add=[("pdf", "ID front.pdf", "PDF"), ("pdf", "ID back.pdf", "PDF")],
                                 title="Converted 2 photos to PDF", sub="Saved in the same folder"),
                            dict(sel=[1, 2], item=0, add=[("pdf", "Merged_2026-12-07_1104.pdf", "PDF")],
                                 title="Merged 2 photos into one PDF", sub="Saved as Merged_2026-12-07_1104.pdf")]),
    "resize-image": D(rows=[("img", "IMG_4410.jpg", "JPG"), ("img", "Passport photo.jpg", "JPG"), ("pdf", "Form.pdf", "PDF")], menu=IMG_MENU,
                      scenes=[dict(sel=[0], item=4, add=[("img", "IMG_4410_resized.jpg", "JPG")],
                                   title="Resized: 5.2 MB to 410 KB", sub="Small enough for email and forms")]),
    "sign-pdf": D(rows=[("pdf", "Lease agreement.pdf", "PDF"), ("pdf", "Invoice 1042.pdf", "PDF"), ("img", "Photo.jpg", "JPG")], menu=PDF_MENU,
                  edit="Lease agreement.pdf",
                  scenes=[dict(sel=[0], item=4, edit=True, add=[("pdf", "Lease agreement_edited.pdf", "PDF")],
                               title="Signed and saved", sub="Lease agreement_edited.pdf")]),
    "split-pdf": D(rows=[("pdf", "Annual report.pdf", "PDF"), ("pdf", "Invoice 1042.pdf", "PDF"), ("xls", "Budget.xlsx", "Excel")], menu=PDF_MENU,
                   scenes=[dict(sel=[0], item=3, add=[("dir", "Annual report_pages", "Folder")],
                                title="Split into 12 pages", sub="Saved in the Annual report_pages folder")]),
    "protect-pdf": D(rows=[("pdf", "Payslip November.pdf", "PDF"), ("pdf", "Tax return.pdf", "PDF"), ("img", "Photo.jpg", "JPG")],
                     menu=["Merge into one PDF", "Compress", "Protect with a password", "Convert PDF to Word", "Edit and sign"],
                     scenes=[dict(sel=[0], item=2, add=[("pdf", "Payslip November_protected.pdf", "PDF")],
                                  title="Password added", sub="Only people with the password can open it")]),
    "pdf-to-word": D(rows=[("pdf", "Offer letter.pdf", "PDF"), ("pdf", "Price list.pdf", "PDF"), ("img", "Photo.jpg", "JPG")],
                     menu=["Merge into one PDF", "Compress", "Convert PDF to Word", "Convert PDF to Excel", "Edit and sign"],
                     scenes=[dict(sel=[0], item=2, add=[("doc", "Offer letter.docx", "Word")],
                                  title="Converted to Word", sub="Edit it in Word, then save it again")]),
    "heic-to-jpg": D(rows=[("img", "IMG_2041.HEIC", "HEIC"), ("img", "IMG_2042.HEIC", "HEIC"), ("pdf", "Notes.pdf", "PDF")], menu=IMG_MENU,
                     scenes=[dict(sel=[0, 1], item=2, add=[("img", "IMG_2041.jpg", "JPG"), ("img", "IMG_2042.jpg", "JPG")],
                                  title="Converted 2 iPhone photos to JPG", sub="Open on any phone or PC")]),
    "rotate-pdf": D(rows=[("pdf", "Scan 0412.pdf", "PDF"), ("pdf", "Invoice 1042.pdf", "PDF"), ("img", "Photo.jpg", "JPG")],
                    menu=["Merge into one PDF", "Compress", "Rotate right", "Split into pages", "Edit and sign"],
                    scenes=[dict(sel=[0], item=2, add=[("pdf", "Scan 0412_rotated.pdf", "PDF")],
                                 title="Rotated every page", sub="Saved next to the original")]),
    "combine-excel": D(rows=[("xls", "January.xlsx", "Excel"), ("xls", "February.xlsx", "Excel"), ("xls", "March.csv", "CSV")],
                       menu=["Combine into one Excel file", "Split sheets into separate files", "Convert to CSV", "Convert CSV to Excel", "Make a ZIP"],
                       scenes=[dict(sel=[0, 1, 2], item=0, add=[("xls", "Combined_2026-12-07_1106.xlsx", "Excel")],
                                    title="Combined 3 files into one workbook", sub="One sheet per file")]),
}


def demo_html(slug):
    d = DEMOS.get(slug)
    if not d:
        return ""
    e = html.escape
    first = d["scenes"][0]
    rows = "".join(f'<div class="frow{" sel" if i in first["sel"] else ""}"><i class="ficon {ic}"></i><span>{e(n)}</span><span class="t">{e(t)}</span></div>'
                   for i, (ic, n, t) in enumerate(d["rows"]))
    m2 = "".join(f'<div class="mi{" go" if i == first["item"] else ""}">{e(x)}</div>' for i, x in enumerate(d["menu"]))
    editor = ""
    if d.get("edit"):
        editor = (f'<div class="editor hide" hidden><div class="ed-bar"><img src="/img/logo.svg" alt="" width="16" height="16"><b>{e(d["edit"])}</b>'
                  '<span class="ed-save">Save</span></div><div class="ed-page"><i class="h"></i><i></i><i></i><i class="s"></i><i></i><i class="s"></i>'
                  '<div class="ed-line"></div><svg class="ed-sign" viewBox="0 0 120 44"><path d="M4 30c8-14 14-22 18-20s-6 26-2 26 10-20 16-20-2 16 2 16 '
                  '8-12 12-12 0 10 4 10 10-8 16-12c4-2 8 0 14-2s12-6 20-8"/></svg></div></div>')
    data = e(json.dumps(d["scenes"], ensure_ascii=False))
    label = f'FilesBolt in the Windows right-click menu: {first["title"]}'
    return f"""
    <figure class="demo tool-demo" data-scenes="{data}" aria-label="{e(label)}">
      <div class="desk" aria-hidden="true">
        <div class="files"><div class="frow head"><span>Name</span><span>Type</span></div>{rows}</div>
        <div class="menu m1"><div class="mi">Open</div><div class="mi">Share</div><div class="mi">Copy as path</div><div class="sep"></div>
          <div class="mi fb"><img src="/img/logo.svg" alt="" width="16" height="16"><span>FilesBolt</span><span class="chev">›</span></div>
          <div class="sep"></div><div class="mi">Properties</div></div>
        <div class="menu m2">{m2}</div>{editor}
        <div class="toast"><img src="/img/logo.svg" alt="" width="28" height="28"><div><strong>{e(first["title"])}</strong><span>{e(first["sub"])}</span></div></div>
      </div>
    </figure>
    <script src="/demo.js" defer></script>"""


# ---------------------------------------------------------------- "What it does" animation (documents, not menus)
PHOTO = ('<svg class="ph" viewBox="0 0 92 70" aria-hidden="true"><rect width="92" height="70" rx="4" fill="#DCE8F7"/>'
         '<circle cx="68" cy="18" r="8" fill="#F5B83D"/><path d="M0 70 30 34 50 56 62 44 92 70z" fill="#7FA7D9"/></svg>')
LINES = '<i></i><i></i><i class="s"></i><i></i><i class="s"></i><i></i>'


def card(kind, title, extra="", cls=""):
    body = PHOTO if kind == "img" else ('<span class="grid"></span>' if kind == "xls" else LINES)
    return f'<div class="pg {kind} {cls}"><b>{html.escape(title)}</b>{body}{extra}</div>'


def it(cls, kind, title, label, extra="", pcls=""):
    return f'<div class="it {cls}">{card(kind, title, extra, pcls)}<small>{html.escape(label)}</small></div>'


def gather(items, res):
    pos = ["g1", "g3"] if len(items) == 2 else ["g1", "g2", "g3"]
    return "".join(it(c, *x) for c, x in zip(pos, items)) + it("res", *res)


def spread(src, outs):
    return it("src", *src) + "".join(it(c, *x) for c, x in zip(["s1", "s2", "s3"], outs))


def one(before, after, kind="tf"):
    return it("before", *before) + it("after", *after)


TABS = '<em class="tabs"><s>Jan</s><s>Feb</s><s>Mar</s></em>'
LOCK = ('<svg class="lock" viewBox="0 0 40 46" aria-hidden="true"><path class="shackle" d="M11 21v-7a9 9 0 0 1 18 0v7" fill="none" '
        'stroke="#121417" stroke-width="4.5" stroke-linecap="round"/><rect x="4" y="20" width="32" height="24" rx="5" fill="#121417"/>'
        '<circle cx="20" cy="31" r="3.5" fill="#FFB800"/></svg>')
SIGN = ('<svg class="sig" viewBox="0 0 120 44" aria-hidden="true"><path d="M4 30c8-14 14-22 18-20s-6 26-2 26 10-20 16-20-2 16 2 16 '
        '8-12 12-12 0 10 4 10 10-8 16-12c4-2 8 0 14-2s12-6 20-8"/></svg>')
ANIMS = {
    "merge-pdf": ("gather", gather([("pdf", "Invoice 1042", "Invoice 1042.pdf"), ("img", "Receipt", "Receipt photo.jpg"),
                                    ("pdf", "Delivery note", "Delivery note.pdf")],
                                   ("pdf", "Merged", "Merged_2026-12-07.pdf · 3 pages", "", "stack"))),
    "jpg-to-pdf": ("gather", gather([("img", "ID front", "ID front.jpg"), ("img", "ID back", "ID back.jpg")],
                                    ("pdf", "ID front + back", "One PDF · 2 pages", "", "stack"))),
    "combine-excel": ("gather", gather([("xls", "January", "January.xlsx"), ("xls", "February", "February.xlsx"), ("xls", "March", "March.csv")],
                                       ("xls", "Combined", "One workbook · 3 sheets", TABS, "stack"))),
    "split-pdf": ("spread", spread(("pdf", "Annual report", "Annual report.pdf · 3 pages", "", "stack"),
                                   [("pdf", "Page 1", "Annual report_page1.pdf"), ("pdf", "Page 2", "Annual report_page2.pdf"),
                                    ("pdf", "Page 3", "Annual report_page3.pdf")])),
    "pdf-to-jpg": ("spread", spread(("pdf", "Brochure", "Brochure.pdf · 3 pages", "", "stack"),
                                    [("img", "Page 1", "Brochure_page1.jpg"), ("img", "Page 2", "Brochure_page2.jpg"),
                                     ("img", "Page 3", "Brochure_page3.jpg")])),
    "compress-pdf": ("shrink", one(("pdf", "Scanned contract", "Scanned contract.pdf · 4.8 MB"),
                                   ("pdf", "Scanned contract", "Scanned contract_compressed.pdf · 1.1 MB"))),
    "resize-image": ("shrink", one(("img", "IMG_4410", "IMG_4410.jpg · 5.2 MB"), ("img", "IMG_4410", "IMG_4410_resized.jpg · 410 KB"))),
    "heic-to-jpg": ("swap", one(("img", "IMG_2041", "IMG_2041.HEIC · opens only on Apple", '<em class="tag">HEIC</em>'),
                                ("img", "IMG_2041", "IMG_2041.jpg · opens everywhere", '<em class="tag ok">JPG</em>'))),
    "pdf-to-word": ("swap", one(("pdf", "Offer letter", "Offer letter.pdf", '<em class="tag">PDF</em>'),
                                ("doc", "Offer letter", "Offer letter.docx · edit it in Word", '<em class="tag w">W</em><span class="caret"></span>'))),
    "rotate-pdf": ("turn", one(("pdf", "Scan 0412", "Scan 0412.pdf · sideways"), ("pdf", "Scan 0412", "Scan 0412_rotated.pdf · the right way up"))),
    "protect-pdf": ("lock", one(("pdf", "Payslip", "Payslip November.pdf"), ("pdf", "Payslip", "Payslip November_protected.pdf · password needed", LOCK))),
    "unlock-pdf": ("unlock", one(("pdf", "Bank statement", "Bank statement.pdf · locked", LOCK),
                                 ("pdf", "Bank statement", "A copy without the password", ""))),
    "watermark-pdf": ("stamp", one(("pdf", "Draft report", "Draft report.pdf"),
                                   ("pdf", "Draft report", "CONFIDENTIAL on every page", '<em class="wm">CONFIDENTIAL</em>'))),
    "sign-pdf": ("sign", one(("pdf", "Lease agreement", "Lease agreement.pdf", '<span class="sline"></span>'),
                             ("pdf", "Lease agreement", "Lease agreement_edited.pdf · signed", '<span class="sline"></span>' + SIGN))),
}


def anim_html(slug):
    a = ANIMS.get(slug)
    if not a:
        return ""
    return f'\n    <figure class="anim a-{a[0]}" aria-hidden="true"><div class="stage">{a[1]}</div></figure>'


def page(slug, p):
    url = f"https://filesbolt.com/{slug}/"
    head = TPL[:HEAD_END]
    head = re.sub(r"<title>.*?</title>", f"<title>{html.escape(p['title'])} | FilesBolt</title>", head, flags=re.S)
    head = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{html.escape(p["desc"])}">', head)
    head = re.sub(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{url}">', head)
    alts = [(c, d) for c, d in (("hi", "HI"), ("es", "ES")) if slug in globals().get(d, {})]
    if alts:
        links = f'<link rel="alternate" hreflang="en" href="{url}">' + "".join(
            f'\n<link rel="alternate" hreflang="{c}" href="https://filesbolt.com/{c}/{slug}/">' for c, _ in alts)
        head = head.replace(f'<link rel="canonical" href="{url}">', f'<link rel="canonical" href="{url}">\n' + links, 1)
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "HowTo", "name": p["h1"], "step": [{"@type": "HowToStep", "position": i + 1, "text": s} for i, s in enumerate(p["steps"])]},
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in p["faq"]]},
    ]}
    head = head.replace("</head>", f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>\n</head>')
    steps = "".join(f"<li>{html.escape(s)}</li>" for s in p["steps"])
    faq = "".join(f"<details><summary>{html.escape(q)}</summary><p>{html.escape(a)}</p></details>" for q, a in p["faq"])
    others = "".join(f'<a class="more-card" href="/{s}/"><b>{html.escape(PAGES[s]["h1"].split(",")[0])}</b>'
                     f'<span>{html.escape(PAGES[s]["desc"].split(". ")[0].rstrip("."))}</span></a>' for s in PAGES if s != slug)
    body = f"""<main class="doc">
  <div class="wrap narrow">
    <h1>{html.escape(p['h1'])}</h1>
    <p>{p['intro']}</p>{anim_html(slug)}
    <h2>How to do it</h2>
    <ol>{steps}</ol>{demo_html(slug)}
    <p><a class="btn" id="tool-dl" href="/#download">Download FilesBolt for Windows</a></p>
    <script>
    (function () {{   // phones and Macs: the button points to their own download
      var ua = navigator.userAgent, en = /^en/.test(document.documentElement.lang), a = document.getElementById("tool-dl");
      var ios = /iPhone|iPad|iPod/.test(ua) || (/Macintosh/.test(ua) && navigator.maxTouchPoints > 1);
      var d = ios ? ["https://apps.apple.com/app/id6839746768", "Get FilesBolt on the App Store"]
        : /Android/.test(ua) ? ["https://play.google.com/store/apps/details?id=com.filesbolt.app", "Get FilesBolt on Google Play"]
        : /Macintosh|Mac OS X/.test(ua) ? ["/#download", "Download FilesBolt for Mac"] : null;
      if (d && a) {{ a.href = d[0]; if (en) a.textContent = d[1]; }}
    }})();
    </script>
    <h2>Why offline?</h2>
    <p>Online PDF websites make you upload your files to their servers. FilesBolt does the same jobs on your own computer, so
    your contracts, IDs and invoices never leave it. It works without internet, with no file size limits and no waiting for uploads.</p>
    <h2>Questions</h2>
    <div class="qa">{faq}</div>
    <h2>More things FilesBolt does</h2>
    <nav class="more" aria-label="More tools">{others}</nav>
  </div>
</main>"""
    return head + body + TPL[FOOT_START:]




# ---------------------------------------------------------------- Hindi versions of the most-searched guides
HI = {
    "merge-pdf": dict(
        title="PDF फ़ाइलें ऑफ़लाइन जोड़ें (Windows)", h1="PDF फ़ाइलों को एक में जोड़ें, बिना अपलोड किए",
        desc="अपने PC पर PDF, फ़ोटो और Word फ़ाइलों को एक PDF में जोड़ें। राइट-क्लिक करें, Merge चुनें, हो गया।",
        intro="File Explorer में फ़ाइलें चुनें, राइट-क्लिक करें और <b>FilesBolt → Merge into one PDF</b> चुनें। जुड़ी हुई PDF "
              "एक-दो सेकंड में उसी फ़ोल्डर में आ जाती है। कुछ भी अपलोड नहीं होता।",
        steps=["File Explorer में PDF, फ़ोटो या Word फ़ाइलें चुनें।", "राइट-क्लिक करें और FilesBolt → Merge into one PDF चुनें।",
               "उसी फ़ोल्डर में Merged.pdf मिलेगी।"],
        faq=[("क्या मैं क्रम बदल सकता हूँ?", "हाँ। FilesBolt खोलें, फ़ाइलें जोड़ें, उन्हें खींचकर क्रम बदलें और Merge पर क्लिक करें।"),
             ("क्या फ़ाइल के आकार की कोई सीमा है?", "नहीं। सब कुछ आपके PC पर चलता है, इसलिए अपलोड की कोई सीमा नहीं है।")]),
    "compress-pdf": dict(
        title="PDF का आकार ऑफ़लाइन छोटा करें", h1="PDF को छोटा करें, बिना अपलोड किए",
        desc="ईमेल के लिए PDF और फ़ोटो अपने PC पर छोटे करें। FilesBolt कॉपी तभी बनाता है जब वह सच में छोटी हो।",
        intro="PDF पर राइट-क्लिक करें और <b>FilesBolt → Compress</b> चुनें। मूल फ़ाइल के पास एक छोटी कॉपी बन जाती है।",
        steps=["File Explorer में PDF पर राइट-क्लिक करें।", "FilesBolt → Compress चुनें।", "छोटी कॉपी मूल फ़ाइल के पास सेव हो जाती है।"],
        faq=[("क्या क्वालिटी खराब होगी?", "टेक्स्ट साफ़ रहता है। PDF के अंदर की तस्वीरें पेज के हिसाब से छोटी की जाती हैं।"),
             ("मेरी फ़ाइल छोटी क्यों नहीं हुई?", "कुछ PDF पहले से ही छोटी होती हैं। FilesBolt कभी बड़ी फ़ाइल नहीं देता।")]),
    "resize-image": dict(
        title="फ़ोटो का साइज़ छोटा करें: 100 KB से 1 MB तक", h1="फ़ॉर्म और ईमेल के लिए फ़ोटो छोटी करें",
        desc="सरकारी फ़ॉर्म, नौकरी के आवेदन और ईमेल के लिए फ़ोटो को 100 KB, 200 KB, 500 KB या 1 MB से कम करें। अपने PC पर।",
        intro="फ़ोटो पर राइट-क्लिक करें और <b>FilesBolt → Resize for email (under 500 KB)</b> चुनें। ऐप में आप 100 KB से कम "
              "भी चुन सकते हैं, जो कई ऑनलाइन फ़ॉर्म माँगते हैं।",
        steps=["फ़ोटो पर राइट-क्लिक करें।", "FilesBolt → Resize for email (under 500 KB) चुनें।", "हर फ़ोटो के पास एक छोटी कॉपी सेव होती है; मूल नहीं बदलती।"],
        faq=[("क्या सरकारी फ़ॉर्म के लिए 100 KB से कम कर सकते हैं?", "हाँ। ऐप में Resize images → Under 100 KB चुनें।"),
             ("क्या मोबाइल की फ़ोटो उलटी हो जाएँगी?", "नहीं। साइज़ बदलने से पहले फ़ोटो सीधी कर दी जाती है।")]),
    "sign-pdf": dict(
        title="PDF पर ऑफ़लाइन हस्ताक्षर करें", h1="अपने PC पर PDF पर हस्ताक्षर करें और भरें",
        desc="PDF में अपने हस्ताक्षर, टेक्स्ट, तारीख और टिक जोड़ें, बिना इंटरनेट के। आपके हस्ताक्षर आपके PC पर ही रहते हैं।",
        intro="PDF पर राइट-क्लिक करें और <b>FilesBolt → Edit and sign</b> चुनें। एक बार हस्ताक्षर बनाएँ, उसे रखें, टेक्स्ट या आज की "
              "तारीख जोड़ें और सेव करें।",
        steps=["PDF पर राइट-क्लिक करें और FilesBolt → Edit and sign चुनें।", "अपने हस्ताक्षर, टेक्स्ट या तारीख जोड़ें।",
               "Save पर क्लिक करें: मूल फ़ाइल के पास _edited कॉपी बन जाती है।"],
        faq=[("क्या मेरे हस्ताक्षर अपलोड होते हैं?", "नहीं। वे सिर्फ़ आपके PC पर सेव रहते हैं।")]),
    "jpg-to-pdf": dict(
        title="फ़ोटो से PDF बनाएँ (JPG, HEIC)", h1="फ़ोटो से PDF बनाएँ, बिना अपलोड किए",
        desc="JPG, PNG और iPhone की HEIC फ़ोटो को अपने PC पर PDF में बदलें। हर फ़ोटो की अलग PDF या सभी की एक PDF।",
        intro="फ़ोटो चुनें, राइट-क्लिक करें और <b>FilesBolt → Convert to PDF</b> चुनें, या सबको एक फ़ाइल में रखने के लिए "
              "<b>Merge into one PDF</b> चुनें।",
        steps=["File Explorer में फ़ोटो चुनें।", "राइट-क्लिक: FilesBolt → Convert to PDF (या Merge into one PDF)।", "PDF फ़ोटो के पास सेव हो जाती है।"],
        faq=[("क्या iPhone की HEIC फ़ोटो चलेंगी?", "हाँ, HEIC के साथ JPG, PNG, WEBP और TIFF भी।")]),
}



ES = {
    "merge-pdf": dict(
        title="Unir PDF sin conexión en Windows", h1="Une PDF en un solo archivo, sin subirlos",
        desc="Combina PDF, fotos y archivos de Word en un solo PDF en tu PC. Clic derecho, Unir, listo.",
        intro="Selecciona los archivos en el Explorador, haz clic derecho y elige <b>FilesBolt → Merge into one PDF</b>. "
              "El PDF unido aparece en la misma carpeta en un par de segundos. No se sube nada.",
        steps=["Selecciona los PDF, fotos o archivos de Word en el Explorador.", "Clic derecho: FilesBolt → Merge into one PDF.",
               "Encontrarás Merged.pdf en la misma carpeta."],
        faq=[("¿Puedo cambiar el orden?", "Sí. Abre FilesBolt, añade los archivos, arrástralos al orden que quieras y pulsa Merge."),
             ("¿Hay límite de tamaño?", "No. Todo se hace en tu PC, así que no hay límite de subida.")]),
    "compress-pdf": dict(
        title="Comprimir PDF sin conexión", h1="Reduce el tamaño de tus PDF, sin subirlos",
        desc="Reduce PDF y fotos para el correo en tu propio PC. FilesBolt solo guarda una copia si de verdad es más pequeña.",
        intro="Haz clic derecho en un PDF y elige <b>FilesBolt → Compress</b>. Junto al original aparece una copia más pequeña.",
        steps=["Clic derecho en el PDF.", "Elige FilesBolt → Compress.", "La copia reducida se guarda junto al original."],
        faq=[("¿Pierde calidad?", "El texto sigue nítido. Las imágenes se ajustan a lo que necesita la página."),
             ("¿Se suben mis archivos?", "No. Todo ocurre en tu ordenador.")]),
    "resize-image": dict(
        title="Reducir el tamaño de fotos: menos de 100 KB a 1 MB", h1="Fotos más pequeñas para correo y formularios",
        desc="Reduce fotos en tu PC a menos de 100 KB, 200 KB, 500 KB o 1 MB para formularios con límite de tamaño.",
        intro="Haz clic derecho en una foto y elige <b>FilesBolt → Resize for email (under 500 KB)</b>. En la aplicación también "
              "puedes elegir menos de 100 KB, lo que piden muchos formularios en línea.",
        steps=["Clic derecho en las fotos.", "Elige FilesBolt → Resize for email (under 500 KB).", "Se guarda una copia más pequeña junto a cada foto."],
        faq=[("¿Se giran las fotos del móvil?", "No. Se ponen derechas antes de reducirlas.")]),
    "sign-pdf": dict(
        title="Firmar un PDF sin conexión en Windows", h1="Firma y rellena PDF en tu PC",
        desc="Añade tu firma, texto, fechas y marcas a un PDF sin internet. Tu firma se queda en tu PC.",
        intro="Haz clic derecho en un PDF y elige <b>FilesBolt → Edit and sign</b>. Dibuja tu firma una vez, colócala, añade texto "
              "o la fecha de hoy y guarda.",
        steps=["Clic derecho en el PDF: FilesBolt → Edit and sign.", "Añade tu firma, texto o fecha.", "Guarda: aparece una copia _edited junto al original."],
        faq=[("¿Se sube mi firma?", "No. Solo se guarda en tu PC para reutilizarla.")]),
    "jpg-to-pdf": dict(
        title="Fotos a PDF (JPG, HEIC) sin conexión", h1="Convierte fotos en PDF, sin subirlas",
        desc="Convierte fotos JPG, PNG y HEIC de iPhone en PDF en tu PC. Un PDF por foto o todas en uno.",
        intro="Selecciona las fotos, haz clic derecho y elige <b>FilesBolt → Convert to PDF</b>, o <b>Merge into one PDF</b> para "
              "ponerlas todas en un archivo.",
        steps=["Selecciona las fotos en el Explorador.", "Clic derecho: FilesBolt → Convert to PDF (o Merge into one PDF).", "El PDF se guarda junto a las fotos."],
        faq=[("¿Funciona con fotos HEIC del iPhone?", "Sí, además de JPG, PNG, WEBP y TIFF.")]),
}

if __name__ == "__main__":
    for slug, p in HI.items():
        d = ROOT / "hi" / slug
        d.mkdir(parents=True, exist_ok=True)
        h = page(slug, p).replace('<html lang="en">', '<html lang="hi">', 1)
        h = h.replace(f'<link rel="canonical" href="https://filesbolt.com/{slug}/">',
                      f'<link rel="canonical" href="https://filesbolt.com/hi/{slug}/">', 1)
        h = h.replace("<h2>How to do it</h2>", "<h2>कैसे करें</h2>").replace("<h2>Why offline?</h2>", "<h2>ऑफ़लाइन क्यों?</h2>")
        h = h.replace("<h2>Questions</h2>", "<h2>सवाल</h2>").replace("Download FilesBolt for Windows", "Windows के लिए FilesBolt डाउनलोड करें")
        h = re.sub(r"<p>Online PDF websites.*?uploads\.</p>", "<p>ऑनलाइन PDF वेबसाइटें आपकी फ़ाइलें अपने सर्वर पर अपलोड करवाती हैं। "
                   "FilesBolt यही काम आपके अपने कंप्यूटर पर करता है, इसलिए आपके दस्तावेज़, ID और बिल कहीं नहीं जाते। "
                   "यह बिना इंटरनेट के भी चलता है।</p>", h, flags=re.S)
        h = re.sub(r"<h2>More things FilesBolt does</h2>\s*<nav class=\"more\".*?</nav>", "", h, flags=re.S)
        (d / "index.html").write_text(h, encoding="utf-8")
    print(len(HI), "Hindi pages")

if __name__ == "__main__":  # English pages
    for slug, p in PAGES.items():
        d = ROOT / slug
        d.mkdir(exist_ok=True)
        (d / "index.html").write_text(page(slug, p), encoding="utf-8")
    print(len(PAGES), "pages")

if __name__ == "__main__":  # Spanish pages
    for slug, p in ES.items():
        d = ROOT / "es" / slug
        d.mkdir(parents=True, exist_ok=True)
        h = page(slug, p).replace('<html lang="en">', '<html lang="es">', 1)
        h = h.replace(f'<link rel="canonical" href="https://filesbolt.com/{slug}/">', f'<link rel="canonical" href="https://filesbolt.com/es/{slug}/">', 1)
        h = h.replace("<h2>How to do it</h2>", "<h2>Cómo hacerlo</h2>").replace("<h2>Why offline?</h2>", "<h2>¿Por qué sin conexión?</h2>")
        h = h.replace("<h2>Questions</h2>", "<h2>Preguntas</h2>").replace("Download FilesBolt for Windows", "Descargar FilesBolt para Windows")
        h = re.sub(r"<p>Online PDF websites.*?uploads\.</p>", "<p>Las webs de PDF en línea te hacen subir tus archivos a sus servidores. "
                   "FilesBolt hace lo mismo en tu propio ordenador, así que tus contratos, documentos de identidad y facturas no salen de él. "
                   "Funciona sin internet.</p>", h, flags=re.S)
        h = re.sub(r"<h2>More things FilesBolt does</h2>\s*<nav class=\"more\".*?</nav>", "", h, flags=re.S)
        (d / "index.html").write_text(h, encoding="utf-8")
    print(len(ES), "Spanish pages")
