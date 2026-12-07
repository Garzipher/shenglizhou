"""Build the independent Chinese GDRY page collection from its resume profile."""
from html import escape
from urllib.parse import urlsplit, urlunsplit
from lxml import html

ROUTES = {
    '首页': 'index-gdry.html',
    '关于': 'about-gdry.html',
    '技能': 'skills-gdry.html',
    '项目': 'projects-gdry.html',
    '经历': 'career-gdry.html',
    '简历': 'resume-gdry.html',
}


def fill(element, markup):
    for child in list(element):
        element.remove(child)
    element.text = None
    for child in html.fragments_fromstring(markup):
        element.append(child)


def emphasized(text, phrase):
    assert phrase in text
    before, _, after = text.partition(phrase)
    return escape(before) + '<strong>' + escape(phrase) + '</strong>' + escape(after)


def update_job_header(item, job):
    title = item.xpath('.//div[@class="content-div"]')[0]
    (title[0] if len(title) else title).text = job['role'] + '，' + job['company']
    for badge, date in zip(item.xpath('.//time'), (job['start'], job['end'])):
        if date == '至今':
            badge.attrib.pop('datetime', None)
            badge[0].text = badge[1].text = None
            badge[2].text = date
            continue
        year, month, *day = date.split('.')
        badge.set('datetime', date.replace('.', '-'))
        badge[0].text = day[0] if day else ''
        badge[1].text = str(int(month)) + '月'
        badge[2].text = year


def prepare(document, filename, description):
    document.find('body').set('data-variant', 'gdry')
    for li in document.xpath('//ul[contains(@class,"author__urls")]/li[i[contains(@class,"fa-location-arrow") or contains(@class,"fa-birthday-cake")]]'):
        li.getparent().remove(li)
    for paragraph in document.xpath('//div[@class="author__urls_sm"]/p'):
        paragraph.getparent().remove(paragraph)
    icon = '<svg aria-hidden="true" viewBox="0 0 16 16" width="16" height="16" style="vertical-align:-0.15em;fill:currentColor"><path d="M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38v-1.49c-2.23.48-2.7-.54-2.7-.54-.36-.92-.89-1.17-.89-1.17-.73-.5.06-.49.06-.49.8.06 1.22.82 1.22.82.71 1.21 1.87.86 2.33.66.07-.52.28-.86.51-1.06-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82a7.66 7.66 0 0 1 4 0c1.53-1.03 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.28.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48v2.19c0 .21.15.46.55.38A8.01 8.01 0 0 0 16 8c0-4.42-3.58-8-8-8Z"/></svg>'
    url = 'https://github.com/Garzipher'
    for ul in document.xpath('//ul[contains(@class,"author__urls")]'):
        ul.append(html.fragment_fromstring('<li style="white-space:normal;overflow-wrap:break-word"><a href="' + url + '" target="_blank" rel="noopener noreferrer">' + icon + ' <span style="margin-left:0.5rem">GitHub</span></a></li>'))
    for div in document.xpath('//div[@class="author__urls_sm"]'):
        div.append(html.fragment_fromstring('<a href="' + url + '" target="_blank" rel="noopener noreferrer" aria-label="GitHub" style="margin-left:0.35em">' + icon + '</a>'))
    button = document.xpath('//nav[@id="site-nav"]/button')[0]
    button.set('class', 'hidden')
    button.set('aria-expanded', 'false')
    mapping = {key + '.html': key + '-gdry.html'
               for key in ['index', 'skills', 'projects', 'career', 'resume']}
    for node in document.xpath('//a[@href]'):
        value = urlsplit(node.get('href'))
        if not value.scheme and not value.netloc and value.path in mapping:
            node.set('href', urlunsplit(('', '', mapping[value.path], value.query, value.fragment)))
    for node in document.xpath('//nav//a'):
        label = ''.join(node.itertext()).strip()
        if label in ROUTES:
            node.set('href', ROUTES[label])
            node.attrib.pop('aria-current', None)
            if ROUTES[label] == filename:
                node.set('aria-current', 'page')
    for node in document.xpath('//a[contains(@class,"language-switch")] | //link[@rel="alternate"] | //script[contains(@src,"fast-navigation.js")]'):
        node.getparent().remove(node)
    main = document.get_element_by_id('main')
    main.set('data-variant', 'gdry')
    main.set('data-page', filename[:-len('-gdry.html')])
    label = next(label for label, route in ROUTES.items() if route == filename)
    document.find('head/title').text = '周圣力 - ' + label + ' | GDRY'
    if filename == 'resume-gdry.html':
        document.find('head/title').text = '周圣力 - 项目管理与实施交付'
    document.xpath('//meta[@name="description"]')[0].set('content', description)
    return document


def build_pages(site, profile, resume_document):
    def template(name):
        return html.fromstring((site / (name + '.html')).read_bytes())
    def content(document):
        return document.xpath('//section[@class="page-content"]')[0]
    documents = {'resume-gdry.html': resume_document}

    home = template('index')
    section = content(home)
    intro = section.xpath('./p')
    intro[0].text = '周圣力，毕业于岭南师范学院数据科学与大数据技术专业。' + profile['summary']
    intro[1].text = '工作中注重理解业务需求与实际使用场景，具备测试设计、问题分析、自动化验证和交付支持经验。善于运用 Python、Codex Agent 等工具改进工作流程，通过梳理问题、验证结果和跨团队协作推动问题解决。对软件技术与 AI 应用保持兴趣，希望持续学习和探索，用技术解决实际问题。'
    intro[2].text = '个人项目 RainSoul 从自己的长篇写作需求出发，负责需求拆分、UI 方案和验收要求，通过 Codex Agent 推进实现，并跟进 Git 版本迭代与问题修复。'
    timeline = section.xpath('./h1[@id="work-experience"]/following-sibling::ul[1]')[0]
    for item, job in zip(timeline, profile['work']):
        update_job_header(item, job)
    for item in list(timeline)[len(profile['work']):]:
        timeline.remove(item)
    campus = profile['campus']
    campus_entry = '<a href="career-gdry.html#campus-experience">' + escape(campus['name']) + '</a>'
    campus_entry += ' · ' + escape(campus['role']) + ' · ' + escape(campus['dates'])
    project_heading = section.xpath('./h1[@id="project-experience"]')[0]
    project_heading.addprevious(html.fromstring('<h1>校园经历</h1>'))
    project_heading.addprevious(html.fromstring('<ul class="date-ul"><li>' + campus_entry + '</li></ul>'))
    testing_project = profile['testing_project']
    projects_list = section.xpath('./h1[@id="project-experience"]/following-sibling::ul[1]')[0]
    for entry in projects_list.xpath('./li[a[@href="projects.html#ai-testing-platform"]]'):
        projects_list.remove(entry)
    projects_list.insert(0, html.fromstring('<li><a href="projects-gdry.html#ai-testing-platform">' + escape(testing_project['name'])
                                         + '</a> · <time>' + escape(testing_project['dates']) + '</time></li>'))
    documents['index-gdry.html'] = home

    about = template('index')
    fill(content(about), '<h1>关于我</h1><p>' + escape(intro[0].text) + '</p>'
         + '<h1>工作方式</h1><p>' + escape(intro[1].text) + '</p>'
         + '<p><a href="career-gdry.html">查看工作经历</a> · <a href="projects-gdry.html">查看项目经历</a> · <a href="resume-gdry.html">查看完整简历</a></p>')
    documents['about-gdry.html'] = about

    career = template('career')
    headers = content(career).xpath('./ul[contains(@class,"date-ul")]')
    assert len(headers) >= len(profile['work'])
    section = content(career)
    for child in list(section):
        section.remove(child)
    section.text = None
    for header, job in zip(headers, profile['work']):
        update_job_header(header, job)
        section.append(header)
        points = html.fromstring('<ul>' + ''.join('<li>' + emphasized(*item) + '</li>' for item in job['bullets']) + '</ul>')
        section.append(points)
    section.append(html.fromstring('<h1 id="campus-experience">校园经历</h1>'))
    section.append(html.fromstring('<p><strong>' + escape(campus['name']) + '</strong> · '
                                   + escape(campus['role']) + ' · ' + escape(campus['dates']) + '</p>'))
    section.append(html.fromstring('<ul>' + ''.join('<li>' + escape(point) + '</li>' for point in campus['bullets']) + '</ul>'))
    documents['career-gdry.html'] = career

    skills = template('skills')
    groups = [
        ('业务与交付', '业务流程梳理、需求评审、交付验证、版本回归及问题跟进。'),
        ('迭代验证', '测试方案与数据准备、业务场景与用例设计、缺陷复现与复测、版本公告及热修复跟进。'),
        ('接口与数据', 'Apifox、SQL / MySQL；接口验证、业务结果核对及基础并发验证。'),
        ('自动化与 AI 应用', 'Python、Pytest、Playwright、Allure、Midscene；Codex Agent、测试 Skill 配置、用例及缺陷证据模板。'),
        ('系统与移动端', 'Linux、Git、Jenkins、uiautomator2、ADB，用于版本跟踪、回归执行和移动端调试。'),
    ]
    fill(content(skills), '<h1 id="technical-skills">专业技能</h1><ul>'
         + ''.join('<li><strong>' + escape(label) + '：</strong>' + escape(text) + '</li>' for label, text in groups)
         + '</ul><h1 id="language">语言能力</h1><ul><li>' + escape(profile['skills'][1][1]) + '</li></ul>')
    documents['skills-gdry.html'] = skills

    projects = template('projects')
    project = profile['project']
    blocks = ''
    for title, item in zip(['项目背景', '开发协作与验收', '数据与安全'], project['bullets']):
        blocks += '<div style="margin-left:15px;margin-bottom:10px;"><strong style="color:#0077b6;">' + title + '</strong><p style="margin:5px 0 10px 10px;">' + emphasized(*item) + '</p></div>'
    fill(content(projects), '<ul class="date-ul"><li style="line-height:1.8;"><div style="margin-bottom:15px;"><strong style="font-size:1.1rem;color:#023e8a;">'
         + escape(project['name']) + '</strong> · <time>' + escape(project['dates']) + '</time></div><div class="project-skills" style="color:#555;margin-bottom:15px;">'
         + escape(project['skills']) + '</div>' + blocks + '</li></ul>')
    testing_points = ''.join('<li>' + emphasized(*item) + '</li>' for item in testing_project['bullets'])
    testing_entry = '<li id="ai-testing-platform" style="line-height:1.8;margin-bottom:24px;">'
    testing_entry += '<div style="margin-bottom:15px;"><strong style="font-size:1.1rem;color:#023e8a;">' + escape(testing_project['name']) + '</strong> · <time>' + escape(testing_project['dates']) + '</time></div>'
    testing_entry += '<div class="project-skills" style="color:#555;margin-bottom:15px;">' + escape(testing_project['skills']) + '</div>'
    testing_entry += '<ul>' + testing_points + '</ul></li>'
    content(projects).xpath('./ul')[0].insert(0, html.fromstring(testing_entry))
    documents['projects-gdry.html'] = projects
    return {filename: prepare(document, filename, profile['summary']) for filename, document in documents.items()}
