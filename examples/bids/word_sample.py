"""按教学条款现场生成一份 Word 原生试件。只在指定的新路径写入合成件。"""
from io import BytesIO
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from xml.sax.saxutils import escape
from xml.etree import ElementTree as ET

from issue import record

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
REL = "http://schemas.openxmlformats.org/package/2006/relationships"
OFFICE = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"


def sample():
    heading = '<w:pPr><w:pStyle w:val="Heading1"/></w:pPr>'
    def p(s, head=False):
        return (f'<w:p>{heading if head else ""}<w:r><w:t>{escape(s)}</w:t></w:r></w:p>')
    parts = [p("教育标条款摘录（教学合成件，不作凭证）", True)]
    for title, text in record("Z1")[2].items():
        parts += [p(title, True),p(text)]
    result = BytesIO()
    with ZipFile(result,"w",compression=ZIP_DEFLATED) as a:
        a.writestr("[Content_Types].xml",'''<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
<Default Extension="xml" ContentType="application/xml"/>
<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
<Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>
</Types>''')
        def rel(kind, path):
            return f'<Relationships xmlns="{REL}"><Relationship Id="rId1" Type="{OFFICE}/{kind}" Target="{path}"/></Relationships>'
        a.writestr("_rels/.rels",rel("officeDocument","word/document.xml"))
        a.writestr("word/_rels/document.xml.rels",rel("styles","styles.xml"))
        a.writestr("word/styles.xml",f'''<w:styles xmlns:w="{W}">
<w:style w:type="paragraph" w:default="1" w:styleId="Normal">
<w:name w:val="Normal"/><w:pPr><w:spacing w:after="180" w:line="360"/></w:pPr>
<w:rPr><w:rFonts w:eastAsia="宋体"/><w:sz w:val="24"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="Heading1"><w:name w:val="heading 1"/>
<w:basedOn w:val="Normal"/><w:pPr><w:keepNext/><w:outlineLvl w:val="0"/></w:pPr>
<w:rPr><w:b/><w:color w:val="145C50"/><w:sz w:val="29"/></w:rPr></w:style></w:styles>''')
        a.writestr("word/document.xml",f'<w:document xmlns:w="{W}"><w:body>' + "".join(parts) +
                   '<w:sectPr><w:pgSz w:w="11906" w:h="16838"/><w:pgMar w:top="1247" w:right="1247" w:bottom="1247" w:left="1247" w:header="0" w:footer="0" w:gutter="0"/></w:sectPr></w:body></w:document>')
    return result.getvalue()


def read_back(data):
    with ZipFile(BytesIO(data)) as a:
        doc = ET.fromstring(a.read("word/document.xml"))
    result = {}
    for element in doc.findall(f".//{{{W}}}p"):
        text = "".join(n.text or "" for n in element.findall(f".//{{{W}}}t"))
        style = element.find(f"{{{W}}}pPr/{{{W}}}pStyle")
        if style is not None and style.attrib[f"{{{W}}}val"] == "Heading1":
            heading = text
        else:
            assert heading not in result
            result[heading] = text
    return result


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path)
    out = parser.parse_args().out
    data = sample()
    fields = read_back(data)
    assert fields == record("Z1")[2]
    if out:
        with out.open("xb") as f:
            f.write(data)
    print("Word 试件，逐项读回", len(fields), "个栏目。")
