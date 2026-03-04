#!/usr/bin/env python

import sys
import os
from pathlib import Path

from bs4 import BeautifulSoup
import pikepdf

xml_directory_path = '/Users/dfick/dev/pinetec-scjats-html/Sample-XML/74-01-source/xml'
pdf_directory_path = '/Users/dfick/dev/pinetec-scjats-html/Sample-XML/74-01-output/pdfs'
# xml_directory_path = '/Users/dfick/dev/pinetec-scjats-html/Sample-XML/IPA25-source/xml'
# pdf_directory_path = '/Users/dfick/dev/pinetec-scjats-html/Sample-XML/IPA25-output/pdfs'
# xml_directory_path = '/Users/dfick/dev/pinetec-scjats-html/Sample-XML/aep-01-source/xml'
# pdf_directory_path = '/Users/dfick/dev/pinetec-scjats-html/Sample-XML/aep-01-output/pdfs'
# xml_directory_path = '/Users/dfick/dev/pinetec-scjats-html/Sample-XML/aep-supplement-source/xml'
# pdf_directory_path = '/Users/dfick/dev/pinetec-scjats-html/Sample-XML/aep-supplement-output/pdfs'
# xml_directory_path = '/Users/dfick/dev/pinetec-scjats-html/Sample-XML/gcagsj-013-source/xml'
# pdf_directory_path = '/Users/dfick/dev/pinetec-scjats-html/Sample-XML/gcagsj-013-output/pdfs'
# xml_directory_path = '/Users/dfick/dev/pinetec-scjats-html/Sample-XML/sgs-28-01-source/xml'
# pdf_directory_path = '/Users/dfick/dev/pinetec-scjats-html/Sample-XML/sgs-28-01-output/pdfs'
# xml_directory_path = '/Users/dfick/dev/pinetec-scjats-html/Sample-XML/sgs-29-01-source/xml'
# pdf_directory_path = '/Users/dfick/dev/pinetec-scjats-html/Sample-XML/sgs-29-01-output/pdfs'

def list_files(start_path):
    for root, dirs, files in os.walk(start_path):
        for file in files:
            yield os.path.join(root, file)


def fetch_xml(xml_file_path):
    with open(xml_file_path, 'r', encoding='utf-8') as file:
        xml_content = file.read()
    soup = BeautifulSoup(xml_content, 'lxml-xml')
    return soup


def get_authors(soup):
    authors = []
    for author_tag in soup.find_all('contrib', {'contrib-type': 'author'}):
        given_name = ''
        surname = ''
        given_name_tag = author_tag.find('given-names')
        if given_name_tag:
            given_name = given_name_tag.text
        surname_tag = author_tag.find('surname')
        if surname_tag:
            surname = surname_tag.text
        if given_name and surname:
            authors.append(f'{given_name} {surname}')
        elif given_name or surname:
            authors.append(f'{given_name}{surname}')
    return authors


def get_title(soup):
    doctitle = ''
    title_tag = soup.find('article-title')
    if title_tag:
        doctitle = title_tag.text
    return doctitle
    
def get_publisher(soup):
    publisher = ''
    front_tag = soup.find('front')
    if not front_tag:
        return ''
    publisher_tag = front_tag.find('publisher')
    if not publisher_tag:
        return ''
    publisher_name_tag = publisher_tag.find('publisher-name')
    if publisher_name_tag:
        publisher = publisher_name_tag.text
    return publisher

def get_year(soup):
    year = '1800'
    year_tag = soup.find('front').find('pub-date').find('year')
    if year_tag:
        year = year_tag.text
    return year


def get_subject(soup):
    subject = ''
    subject_element = soup.find('subject')
    if subject_element:
        subject_element = subject_element.text
    else:
        subject_element = ''

    journal_title = soup.find('journal-title')
    if journal_title:
        journal_title = journal_title.text
    else:
        journal_title = ''
    
    volume = soup.find('volume')
    if volume:
        volume = volume.text
    else:
        volume = ''

    issue = soup.find('issue')
    if issue:
        issue = issue.text
    else:
        issue = ''

    pages = ''
    fpage = soup.find('fpage')
    if fpage:
        fpage = fpage.text
        print("fpage: ", fpage)
    else:
        fpage = ''

    lpage = soup.find('lpage')
    if lpage:
        lpage = lpage.text
        print("lpage: ", lpage)
    else:
        lpage = ''
        
    if fpage:
        pages = " " + fpage
        if lpage and (fpage != lpage):
            pages = f"Pages {fpage} - {lpage}"
        else:
            pages = f"Page {fpage}"
        
    year = soup.find('front').find('pub-date').find('year')
    if year:
        year=year.text
        print("year: ", year)
    else:
        year=''

    if subject_element:
        journal_title = f"{subject_element}: {journal_title}"

    subject = f"{journal_title}, {year} ({volume}), {pages}"
    return subject

def set_authors(pdf_file_name, authors):
    pdf = pikepdf.open(pdf_file_name, allow_overwriting_input = True)
    with pdf.open_metadata(set_pikepdf_as_editor = True, update_docinfo=True) as meta:
        meta['dc:creator'] = authors
    pdf.save()
    pdf.close()
    print('New author names: ', authors)
    return


def set_title(pdf_file_name, doctitle):
    pdf = pikepdf.open(pdf_file_name, allow_overwriting_input = True)
    with pdf.open_metadata(set_pikepdf_as_editor = True, update_docinfo=True) as meta:
        meta['dc:title'] = doctitle
#         meta['dc:date.issued'] = '2023' // This is not reliable. Adds a new attribute rather than an element.
    pdf.save()
    pdf.close()
    print('New title: ', doctitle)
    return

def set_subject(pdf_file_name, subject):
    pdf = pikepdf.open(pdf_file_name, allow_overwriting_input = True)
    with pdf.open_metadata(set_pikepdf_as_editor = True, update_docinfo=True) as meta:
        meta['dc:description'] = subject
    pdf.save()
    pdf.close()
    print('New Subject: ', subject)
    return

def set_keywords(pdf_file_name, keywords):
    pdf = pikepdf.open(pdf_file_name, allow_overwriting_input = True)
    with pdf.open_metadata(set_pikepdf_as_editor = True, update_docinfo=True) as meta:
        meta['dc:subject'] = keywords
    pdf.save()
    pdf.close()
    print('New Keywords: ', keywords)
    return

def set_year(pdf_file_name, year):
    pdf = pikepdf.open(pdf_file_name, allow_overwriting_input = True)
    with pdf.open_metadata(set_pikepdf_as_editor = True, update_docinfo=True) as meta:
        meta['dc:date.issued'] = year
    pdf.save()
    pdf.close()
    print('Publication year: ', year)
    return


def del_metadata(pdf_file_name):
    pdf = pikepdf.open(pdf_file_name, allow_overwriting_input = True)
    try:
        del pdf.Root.Metadata
    except KeyError:
        pass   
    finally:
        pass
        
    try:
        del pdf.docinfo
    except KeyError:
        pass   
    finally:
        pass
    pdf.save()
    pdf.close()
    return


def process_article(xml_file_path):
    xml_file_name = Path(xml_file_path).name
    print('')
    print(xml_file_name)
    pdf_file_name = xml_file_name.replace('.xml','.pdf')
    pdf_file_path = pdf_directory_path + '/' + pdf_file_name
    soup = fetch_xml(xml_file_path)

    result = del_metadata(pdf_file_path)

    authors = get_authors(soup)
    if authors:
        result = set_authors(pdf_file_path, authors)

    doctitle = get_title(soup)
    result = set_title(pdf_file_path, doctitle)

    subject = get_subject(soup)
    result = set_subject(pdf_file_path, subject)

    publisher = get_publisher(soup)
    if publisher:
        result = set_keywords(pdf_file_path, publisher)

    year = get_year(soup)
    if year != '1800':
        result = set_year(pdf_file_path, year)

for file_path in list_files(xml_directory_path):
    if file_path.endswith('.xml'):
        xml_file_path = file_path
        print(xml_file_path)
        process_article(xml_file_path)

