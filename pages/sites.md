---
title: Every BASH site
sub-title: One map of everything we publish, from our services to the documentation of the tools we build in the open
description: A map of every public BASH Consulting site, from our Denver IT services and case studies to the documentation of each tool we build in the open
author: Amr Abdel-Motaleb
layout: marketing
slug: sites
permalink: /sites/
date: 2026-12-27T12:00:00.000Z
lastmod: 2026-12-27T12:00:00.000Z
draft: false
keywords:
  - BASH Consulting sites
  - BASH site map
  - BASH open-source projects
  - bashOS documentation
  - CSV Grid Editor documentation
  - Label Studio documentation
  - BASH architecture
---
{%- comment -%}
  Renders from two files, so nothing here is kept by hand:
  _data/navigation/main.yml (the main site) and _data/org/published.yml
  (the project sites and repositories, written by scripts/sites/sites.py at
  every deploy). See docs/org-sites.md.
{%- endcomment -%}
{%- assign org = site.data.org.published -%}

## The map

Everything we publish is under one address. The main site is for people who run a business. The project sites document the tools we build in the open. Each one is copied here from its own repository, and the copy is checked against the original several times a day.

<nav class="bash-tree" aria-label="Map of every BASH site">
<ul>
  <li><a class="bash-tree-root" href="/">www.bash-365.com</a>
    <ul>
      <li><span class="bash-tree-group">Main site</span>
        <ul>
        {%- for item in site.data.navigation.main %}
          <li><a href="{{ item.url }}">{{ item.title }}</a></li>
        {%- endfor %}
        </ul>
      </li>
      <li><span class="bash-tree-group">Project sites</span>
        <ul>
        {%- for s in org.sites %}
          {%- assign inner = org.sections | where: "site", s.name %}
          <li><a href="{% if s.copied %}{{ s.path }}{% else %}{{ s.source }}{% endif %}">{{ s.title }}</a>{% if s.page_count > 0 %} <span class="bash-tree-count">{{ s.page_count }} pages</span>{% endif %}
          {%- if inner.size > 0 %}
            <ul class="bash-tree-inline">
            {%- for part in inner %}
              <li><a href="{{ part.path }}">{{ part.title }}</a></li>
            {%- endfor %}
            </ul>
          {%- endif %}
          </li>
        {%- endfor %}
        </ul>
      </li>
    </ul>
  </li>
</ul>
</nav>

## Project sites

{% for s in org.sites %}
{%- assign pages = org.pages | where: "site", s.name -%}
{%- assign inner = org.sections | where: "site", s.name -%}
{%- capture address %}{% if s.copied %}{{ s.path }}{% else %}{{ s.source }}{% endif %}{% endcapture -%}
<section class="bash-card bash-site" aria-labelledby="site-{{ s.name }}">
<div class="card-body">
<h3 class="bash-card-title" id="site-{{ s.name }}"><a href="{{ address }}">{{ s.title }}</a></h3>
<p>{{ s.summary | escape }}</p>
<ul class="bash-site-links">
<li><a href="https://github.com/{{ s.repo }}">Source code</a></li>
<li><a href="{{ s.source }}">Original address</a></li>
</ul>
{%- if inner.size > 0 %}
<details>
<summary>{{ inner.size }} sites inside it, one for each repository</summary>
<ul>
{%- for part in inner %}
<li><a href="{{ part.path }}">{{ part.title | escape }}</a> <span class="bash-tree-count">{{ part.page_count }} pages</span><br><small>{{ part.description | escape }}</small></li>
{%- endfor %}
</ul>
</details>
{%- endif %}
{%- if pages.size > 0 %}
<details>
<summary>{% if inner.size > 0 %}{{ pages.size }} pages about all of them together{% else %}All {{ pages.size }} pages{% endif %}</summary>
<ul>
{%- for p in pages %}
<li><a href="{{ p.path }}">{{ p.title | escape }}</a></li>
{%- endfor %}
</ul>
</details>
{%- endif %}
</div>
</section>
{% endfor %}

## The main site

<ul>
{%- for item in site.data.navigation.main %}
<li><a href="{{ item.url }}">{{ item.title }}</a>
{%- if item.children %}
<ul>
{%- for child in item.children %}
{%- unless child.url == item.url or child.url == page.url %}
<li><a href="{{ child.url }}">{{ child.title | escape }}</a></li>
{%- endunless %}
{%- endfor %}
</ul>
{%- endif %}
</li>
{%- endfor %}
</ul>

For one searchable table of every page on the main site, see the [sitemap](/about/sitemap/).

## Every public repository

Our source code is public too. A repository without a site of its own still has its design, documents and decisions in the architecture site.

<div class="table-responsive">
<table class="table bash-repos">
<thead><tr><th scope="col">Repository</th><th scope="col">What it is</th><th scope="col">On this site</th></tr></thead>
<tbody>
{%- for r in org.repos %}
{%- assign own = org.sites | where: "name", r.site | first %}
{%- assign design = org.sections | where: "title", r.name | first %}
<tr>
<th scope="row"><a href="{{ r.url }}">{{ r.name }}</a></th>
<td>{% if r.description != "" %}{{ r.description | escape }}{% else %}{{ own.summary | escape }}{% endif %}</td>
<td>{% if own %}<a href="{% if own.copied %}{{ own.path }}{% else %}{{ own.source }}{% endif %}">{{ own.title }}</a>{% endif %}{% if own and design %}, {% endif %}{% if design %}<a href="{{ design.path }}">Design of {{ r.name }}</a>{% endif %}</td>
</tr>
{%- endfor %}
</tbody>
</table>
</div>

## Talk to us

We build these tools the way we work for clients: written down, reviewed, and yours to keep. [Book a free consultation](/contact/) to talk about what your business runs on.
