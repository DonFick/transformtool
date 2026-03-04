TOC_PAGE_HEAD = """
<!DOCTYPE html PUBLIC "-//W3C//DTD XHTML 1.1 plus MathML 2.0//EN" "http://www.w3.org/Math/DTD/mathml2/xhtml-math11-f.dtd">
<html xmlns="http://www.w3.org/1999/xhtml" lang="en">
<head>
<meta http-equiv="Content-Type" content="application/xhtml+xml; charset=utf-8" />
<meta http-equiv="X-UA-Compatible" content="IE=edge">
<meta name="viewport" content="width=device-width, initial-scale=1">
<!-- The above 3 meta tags *must* come first in the head; any other head content must come *after* these tags -->

<!-- Latest compiled and minified CSS -->
<link rel="stylesheet" type="text/css" href="https://maxcdn.bootstrapcdn.com/bootstrap/3.3.5/css/bootstrap.min.css">

<!-- Optional theme -->
<link rel="stylesheet" type="text/css" href="https://maxcdn.bootstrapcdn.com/bootstrap/3.3.5/css/bootstrap-theme.min.css">

<!-- Custom styles for this template -->
<link rel="stylesheet" type="text/css" href="/datapages-bootstrap/css/custom.css">

<!-- link href="/customers/global.css" rel="stylesheet" type="text/css" -->

<!-- Latest compiled and minified JavaScript -->
<script type="text/javascript" src="https://maxcdn.bootstrapcdn.com/bootstrap/3.3.5/js/bootstrap.min.js"></script>

<title>$journal_title: Vol. $volume ($year)</title>
<meta name="ti" content="$journal_title: Vol. $volume ($year)" />

<script type="text/javascript">
  (function(i,s,o,g,r,a,m){i['GoogleAnalyticsObject']=r;i[r]=i[r]||function(){
  (i[r].q=i[r].q||[]).push(arguments)},i[r].l=1*new Date();a=s.createElement(o),
  m=s.getElementsByTagName(o)[0];a.async=1;a.src=g;m.parentNode.insertBefore(a,m)
  })(window,document,'script','https://www.google-analytics.com/analytics.js','ga');

  ga('create', 'UA-46184629-2', 'auto');
  ga('send', 'pageview');

</script>

</head>
<body>

<div class="container">

<p><a href="http://www.pinetec.com/index.html" target="_blank"><img src="/datapages-images/pinetec_logo.png" class="img-responsive" width="420" height="93" alt="pinetec_logo.png (17,262 bytes)" /></a></p>

<ol class="breadcrumb">
<li><a href="/">Home</a></li>
<li><a href="../../../tocs/toc.htm">$journal_title</a></li>
<li class="active">Vol. $volume ($year)</li>
</ol>

<div class="content">

<table width="100%" border="0" cellpadding="10" summary="Table of Contents">
<tr valign="top">
<td align="right">
<!--     <img src="../misc/toclogo-gcags.jpg" hspace="10" width="100" height="149" alt="toclogo-gcags.jpg (4,108 bytes)" /> -->
</td>
<td width="100%"><h2>$journal_title<br />
Vol. $volume ($year)</h2></td>
</tr>
</table>

&nbsp;

<table class="table table-striped" summary="Table of Contents">
"""

###################################

TOC_TABLE_ROW = """
<tr valign="top">
<td width="22"><a href="$pdf_path" target="_blank"><img src="../../../misc/pdfdoc.gif" style="border: 0; margin: 0 5px;" width="17" height="17" alt="pdfdoc.gif (963 bytes)" /></a></td>
<td>
<a href="$html_path" target="_blank">$title</a><br />
<em>
$authors
</em><br />
Vol. $volume ($year), Pages $fpage-$lpage
</td>
</tr>
"""

###################################

TOC_PAGE_FOOT = """
</table>


&nbsp;

</div>

<ol class="breadcrumb">
<li><a href="../../../../">Home</a></li>
<li><a href="../../../tocs/toc.htm">$journal_title</a></li>
<li class="active">Vol. $volume ($year)</li>
</ol>

</div>

</body>
</html>
"""
