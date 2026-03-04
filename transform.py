from lxml import etree
import os, sys, io
from pathlib import Path
from utilities import copy_recursive
from string import Template
from PIL import Image

from transformtooltemplates import TOC_PAGE_HEAD, TOC_TABLE_ROW, TOC_PAGE_FOOT

dtd_path = "/Users/dfick/dev/pinetec-scjats-html/transformtools/dtds/SilverchairSpecifications1_46_mathml2"

DEFAULT_NS = [
    "http://specifications.silverchair.com/xsd/1/22/SCJATS-journalpublishing.xsd",
    "http://specifications.silverchair.com/xsd/1/27/SCJATS-journalpublishing.xsd",
    "http://specifications.silverchair.com/xsd/1/47/SCJATS-journalpublishing.xsd",
    ]

os.environ['XML_CATALOG_FILES'] = '/Users/dfick/dev/pinetec-scjats-html/transformtool/catalog.xml'


# Example namespaces you may want to strip from attributes
JATS_NS   = "http://jats.nlm.nih.gov"          # your default set already covers element tags
XLINK_NS  = "http://www.w3.org/1999/xlink" 
MML_NS    = "http://www.w3.org/1998/Math/MathML"
XML_NS    = "http://www.w3.org/XML/1998/namespace"  # usually keep (xml:lang, etc.)
XSI_NS    = "http://www.w3.org/2001/XMLSchema-instance"
# You said you already have this:
# DEFAULT_NS = {JATS_NS}  # adjust to your exact JATS URI(s)


class DTDResolver(etree.Resolver):
    def resolve(self, system_url, public_id, context):
        # Allow resolution from dtd_path
        dtd_full_path = os.path.join(dtd_path, os.path.basename(system_url))
        if os.path.exists(dtd_full_path):
            return self.resolve_filename(dtd_full_path, context)
        return None

def generate_jpegs(source_dir, destination_dir, max_width = 0):
    # Loop through all files in directory
    for filename in os.listdir(source_dir):
        file_path = os.path.join(source_dir, filename)
    
        # Skip non-files
        if not os.path.isfile(file_path):
            continue
    
        try:
            # Open the image
            with Image.open(file_path) as img:
                if max_width > 0:
                    # Calculate new dimensions maintaining aspect ratio
                    width, height = img.size
                    if width > max_width:
                        ratio = max_width / float(width)
                        new_height = int(height * ratio)
                        img = img.resize((max_width, new_height), Image.LANCZOS)
    
                # Convert to RGB (JPEG doesn’t support transparency)
                img = img.convert("RGB")
    
                # Output file path (same name, .jpg extension)
                base_name = os.path.splitext(filename)[0]
                out_path = os.path.join(destination_dir, f"{base_name}.jpg")
                print(out_path)
                # Save as JPEG (quality=85 is a good balance)
                img.save(out_path, "JPEG", quality=90)
    
        except Exception as e:
            print(f"Skipping {filename}: {e}")


def old_strip_default_namespace_everywhere(doc):
    root = doc.getroot()

    # Retag only real Elements that are in the default JATS namespace
    for el in root.iter():
        if not isinstance(el.tag, str):  # skip comments/PIs/etc.
            continue
        q = etree.QName(el)
        if q.namespace in DEFAULT_NS:
            el.tag = q.localname  # move element to no-namespace

    # Remove the now-unused default xmlns on the root, but keep other prefixes
    # (xlink/mml/xsi) if they’re still referenced.
    etree.cleanup_namespaces(root)
    return doc



def strip_default_namespace_everywhere(
        doc,
        strip_attr_namespaces=(XLINK_NS, MML_NS, XSI_NS),   # which attribute namespaces to drop → localname
        keep_attr_namespaces=(XML_NS,)              # namespaces to preserve on attributes
    ):
    root = doc.getroot()

    # 1) Elements: move from the default JATS namespace into no-namespace
    for el in root.iter():
        if not isinstance(el.tag, str):  # skip comments/PIs/etc.
            continue
        q = etree.QName(el)
        if q.namespace in DEFAULT_NS:
            el.tag = q.localname  # element now has no namespace

        # 2) Attributes: rebuild el.attrib, stripping chosen namespaces
        if el.attrib:
            new_attrib = {}
            for k, v in el.attrib.items():
                if not isinstance(k, str):
                    # very rare, defensive
                    new_attrib[k] = v
                    continue

                qk = etree.QName(k)
                ns = qk.namespace

                if ns is None:
                    # already unprefixed, keep as-is
                    new_attrib[k] = v
                elif ns in keep_attr_namespaces:
                    # keep xml:* etc.
                    new_attrib[k] = v
                elif ns in strip_attr_namespaces:
                    # drop the namespace → use the localname only
                    local = qk.localname
                    # If there’s a collision, last one wins; customize if needed
                    new_attrib[local] = v
                else:
                    # attribute from an unknown/preserved ns → keep fully qualified
                    new_attrib[k] = v

            # overwrite attributes in place
            el.attrib.clear()
            el.attrib.update(new_attrib)

    # 3) Remove unused xmlns declarations, preserve ones still referenced
    etree.cleanup_namespaces(root)
    return doc


def get_author_list(tree):
    """
    Extract authors from a JATS XML etree and return a comma-separated string
    in Oxford comma style: 'Alice Smith, Bob Jones, and Carol White'.
    """

    # Find all contributors who are authors (often <contrib contrib-type="author">)
    contribs = tree.xpath('//contrib[@contrib-type="author"]')

    authors = []
    for contrib in contribs:
        surname = contrib.findtext('.//surname')
        given_names = contrib.findtext('.//given-names')

        # Skip if either missing
        if not surname:
            surname = ''
        if not given_names:
            given_names = ''

        # Combine into 'Firstname Lastname'
        authors.append((f"{given_names.strip()} {surname.strip()}").strip())

    # Handle Oxford comma formatting
    if not authors:
        return ""
    elif len(authors) == 1:
        return authors[0]
    elif len(authors) == 2:
        return " and ".join(authors)
    else:
        return f"{', '.join(authors[:-1])}, and {authors[-1]}"



def main():
    print("running")
    toc = ''
    toc_head = Template(TOC_PAGE_HEAD)
    toc_foot = Template(TOC_PAGE_FOOT)
    input_path = "/Users/dfick/dev/pinetec-scjats-html/Sample-XML/74-01-source"
    output_path = "/Users/dfick/dev/pinetec-scjats-html/Sample-XML/74-01-output"
    input_path = "/Users/dfick/dev/pinetec-scjats-html/Sample-XML/IPA25-source"
    output_path = "/Users/dfick/dev/pinetec-scjats-html/Sample-XML/IPA25-output"
    input_path = "/Users/dfick/dev/pinetec-scjats-html/Sample-XML/aep-01-source"
    output_path = "/Users/dfick/dev/pinetec-scjats-html/Sample-XML/aep-01-output"
    input_path = "/Users/dfick/dev/pinetec-scjats-html/Sample-XML/aep-supplement-source"
    output_path = "/Users/dfick/dev/pinetec-scjats-html/Sample-XML/aep-supplement-output"
    input_path = "/Users/dfick/dev/pinetec-scjats-html/Sample-XML/sgs-28-01-source"
    output_path = "/Users/dfick/dev/pinetec-scjats-html/Sample-XML/sgs-28-01-output"
    input_path = "/Users/dfick/dev/pinetec-scjats-html/Sample-XML/sgs-29-01-source"
    output_path = "/Users/dfick/dev/pinetec-scjats-html/Sample-XML/sgs-29-01-output"
    input_path = "/Users/dfick/dev/pinetec-scjats-html/Sample-XML/gcagsj-013-source"
    output_path = "/Users/dfick/dev/pinetec-scjats-html/Sample-XML/gcagsj-013-output"
    input_path = "/Users/dfick/dev/pinetec-scjats-html/Sample-XML/mg-62-02-source"
    output_path = "/Users/dfick/dev/pinetec-scjats-html/Sample-XML/mg-62-02-output"
    input_path = "/Users/dfick/dev/pinetec-scjats-html/Sample-XML/cega-72-02-source"
    output_path = "/Users/dfick/dev/pinetec-scjats-html/Sample-XML/cega-72-02-output"

    html_dir = "html"
    pdf_dir = "pdfs"
    input_path_xml = os.path.join(input_path, "xml")
    input_path_images = os.path.join(input_path, "images")
    input_path_eqs = os.path.join(input_path, "eqs")
    input_path_pdfs = os.path.join(input_path, "pdfs")

    output_path_xml = os.path.join(output_path, "xml")
    output_path_html = os.path.join(output_path, "html")
    output_path_images = os.path.join(output_path, "images")
    output_path_eqs = os.path.join(output_path, "eqs")
    output_path_pdfs = os.path.join(output_path, "pdfs")
    output_path_figs = os.path.join(output_path, "figs")
    output_path_thumbs = os.path.join(output_path, "thumbs")
    
    # Create output paths if they don't exist
    for path in [ output_path_xml, output_path_html, output_path_images,
                  output_path_pdfs, output_path_figs, output_path_eqs,
                  output_path_thumbs,
                ]:
        print(path)
        os.makedirs(path, exist_ok = True)
    
    # if input path exists, create output path and
    # copy over static resources: pdfs, xml, images
    
    if os.path.exists(input_path_xml):
        copy_recursive(input_path_xml, output_path_xml)

    if os.path.exists(input_path_images):
        copy_recursive(input_path_images, output_path_images)

    if os.path.exists(input_path_eqs):
        copy_recursive(input_path_eqs, output_path_eqs)

    if os.path.exists(input_path_pdfs):
        copy_recursive(input_path_pdfs, output_path_pdfs)

    # make full size jpegs
    if os.path.exists(input_path_images):
        generate_jpegs(input_path_images, output_path_figs, max_width=0)

    # make full size jpegs
    if os.path.exists(input_path_eqs):
        generate_jpegs(input_path_eqs, output_path_eqs, max_width=0)

    #make thumbnail jpegs
    if os.path.exists(input_path_eqs):
        generate_jpegs(input_path_eqs, output_path_thumbs, max_width=200)

    #make thumbnail jpegs
    if os.path.exists(input_path_images):
        generate_jpegs(input_path_images, output_path_thumbs, max_width=200)
    
    xsl_file = "modular/main.xsl"

    # Setup the parser
    parser = etree.XMLParser(load_dtd=True, resolve_entities=True)
    parser.resolvers.add(DTDResolver())

    # Setup the XSL
    xsl_doc = etree.parse(xsl_file)
    # Compile XSLT
    transform = etree.XSLT(xsl_doc)
    
    index_list = []
    # Loop over all the files in the directory
    for xml_file in Path(input_path_xml).glob("*.xml"):
#         if "IPA25-F-492.xml" not in str(xml_file):
#             continue
        print(xml_file)
#         print(f"Found: {xml_file.name}")
        # Open or process each XML file as needed
        # Parse XML and XSL
        xml_doc = etree.parse(xml_file, parser)
        
        # remove the default namespace if present
        xml_doc = strip_default_namespace_everywhere(xml_doc)
        doc = etree.fromstring(etree.tostring(xml_doc))
#         print(etree.tostring(
#             xml_doc,
#             pretty_print=True,       # optional: indent nicely
#             xml_declaration=True,    # optional: add <?xml ...?>
#             encoding="UTF-8"         # choose encoding (str → bytes)
#         ))
        ##############################################
        # Apply transform
        params = {
            "xml-basename": etree.XSLT.strparam(xml_file.stem),
            }
        result = transform(xml_doc, **params)
        
        # Write output
        html_filename = xml_file.stem + ".html"
        relative_output_file = os.path.join(html_dir, html_filename)
#         print(xml_doc.xpath("//self-uri/@href"))
        if xml_doc.xpath("//self-uri/@href"):
            pdf_filename = xml_doc.xpath("//self-uri/@href")[0]
            print(pdf_filename)
        else:
            pdf_filename = ''
            print('pdf not defined via //self-uri/@href')
#         sys.exit(0)
#         relative_pdf_file  = os.path.join(pdf_dir, pdf_filename)
        fpage = xml_doc.xpath("//article-meta/fpage/text()")[0]
        fpage_numeric = 0
        try:
            fpage_numeric = int(fpage)
        except ValueError:
            print(f"Error: '{fpage}' cannot be converted to an integer. Using ")

        index_list += [{'html_filename':html_filename, 
                        'html_path':relative_output_file,
                        'title': xml_doc.xpath("string(//article-title)"),
                        'journal_title': xml_doc.xpath("string(//journal-title)"),
                        'volume': xml_doc.xpath("string(//article-meta/volume)"),
                        'issue': xml_doc.xpath("string(//article-meta/issue)"),
                        'year': xml_doc.xpath("string(//article-meta/pub-date/year)"),
                        'fpage': fpage,
                        'fpage_numeric': fpage_numeric,
                        'lpage': xml_doc.xpath("string(//article-meta/lpage)"),
                        'authors': get_author_list(xml_doc),
                        'pdf_path': pdf_filename,
                        }]
        absolute_output_file = os.path.join(output_path, relative_output_file)
        with open(absolute_output_file, "wb") as f:
            f.write(etree.tostring(
                result,
                pretty_print=True,
                encoding="UTF-8",
                method="html", ))

        ## Build out corresponding figure pages            
        figure_ids = xml_doc.xpath("//fig/@id")        
        for figure_id in figure_ids:
            print(figure_id)
            if not os.path.exists(output_path_figs):
                os.makedirs(output_path_figs)
            #############################################
            # Build a figure page
            params = {
                "xml-basename": etree.XSLT.strparam(xml_file.stem),
                "figure-id": etree.XSLT.strparam(figure_id),
            }
            result = transform(xml_doc, **params)
            # Write output
            figfilename = os.path.join(output_path_figs,xml_file.stem+"."+figure_id+".html")
            with open(figfilename, "wb") as f:
                f.write(etree.tostring(result, pretty_print=True, encoding="UTF-8", method="html", ))

    # Sort the index_list by fpage
    sorted_index_list = sorted(index_list, key=lambda x: (x['fpage_numeric'], x['fpage']))
    index_list = sorted_index_list
#     print(index_list)
    if index_list:
        toc = toc_head.substitute(
            journal_title = index_list[0]["journal_title"],
            volume =  index_list[0]["volume"],
            year =  index_list[0]["year"],
        )            

    for item in index_list:
        toc_row = Template(TOC_TABLE_ROW)
        
        toc += toc_row.substitute(
            title = item["title"],
            volume = item["volume"],
            year = item["year"],
            fpage = item["fpage"],
            lpage = item["lpage"],
            authors = item["authors"],
            html_path = item["html_path"],
            pdf_path = item["pdf_path"]
        )
    if index_list:
        toc += toc_foot.substitute(
            journal_title = index_list[0]["journal_title"],
            volume = item["volume"],
            year = item["year"],
        )

    toc_filename = os.path.join(output_path,"toc.html")
    with open(toc_filename, "w") as f: 
        f.write(toc)        
main()