#!/usr/bin/env python3
"""
GEO诊断工具 - Generative Engine Optimization Diagnostics
针对AI搜索引擎（ChatGPT、Claude、Perplexity等）的优化诊断
"""

import requests
from bs4 import BeautifulSoup
import json
import re
from datetime import datetime

class GEODiagnostics:
    def __init__(self, base_url):
        self.base_url = base_url
        self.results = []
        self.score = 0
        self.max_score = 100
        
    def check_page(self, path="/"):
        """检查单个页面的GEO优化情况"""
        url = self.base_url.rstrip('/') + path
        print(f"\n{'='*60}")
        print(f"GEO诊断: {url}")
        print('='*60)
        
        try:
            response = requests.get(url, timeout=15, headers={
                'User-Agent': 'Mozilla/5.0 (compatible; AIGeoBot/1.0)'
            })
            soup = BeautifulSoup(response.text, 'html.parser')
            
            result = {
                'url': url,
                'path': path,
                'status': response.status_code,
                'checks': {}
            }
            
            # 1. 检查标题层级结构（H1-H6）
            result['checks']['heading_structure'] = self.check_heading_structure(soup)
            
            # 2. 检查FAQ/QA结构化数据
            result['checks']['faq_structured_data'] = self.check_faq_structured_data(soup)
            
            # 3. 检查E-E-A-T信号
            result['checks']['eeat_signals'] = self.check_eeat_signals(soup, url)
            
            # 4. 检查内容可读性和AI友好性
            result['checks']['ai_readability'] = self.check_ai_readability(soup)
            
            # 5. 检查Schema Markup完整性
            result['checks']['schema_markup'] = self.check_schema_markup(soup)
            
            # 6. 检查内部链接结构
            result['checks']['internal_linking'] = self.check_internal_linking(soup, url)
            
            # 7. 检查图片alt属性（AI可理解）
            result['checks']['image_alt'] = self.check_image_alt(soup)
            
            # 8. 检查页面加载速度（AI爬虫友好）
            result['checks']['crawlability'] = self.check_crawlability(response)
            
            self.results.append(result)
            return result
            
        except Exception as e:
            print(f"❌ 错误: {e}")
            return None
    
    def check_heading_structure(self, soup):
        """检查标题层级结构（AI理解内容的关键）"""
        print("\n📋 检查1: 标题层级结构（H1-H6）")
        
        headings = []
        for i in range(1, 7):
            tags = soup.find_all(f'h{i}')
            headings.extend([(i, tag.get_text().strip()) for tag in tags])
        
        if not headings:
            print("  ❌ 未找到任何标题标签")
            return {'score': 0, 'issues': ['缺少标题标签'], 'recommendation': '添加H1-H6标题结构'}
        
        # 检查是否有H1
        h1_count = len([h for h in headings if h[0] == 1])
        if h1_count == 0:
            print("  ⚠️  缺少H1标签")
            score = 5
        elif h1_count > 1:
            print(f"  ⚠️  找到{h1_count}个H1标签（建议只保留1个）")
            score = 8
        else:
            print("  ✅ H1标签正确（1个）")
            score = 10
        
        # 检查标题层级是否跳跃
        levels = [h[0] for h in headings]
        has_jump = any(levels[i+1] - levels[i] > 1 for i in range(len(levels)-1))
        if has_jump:
            print("  ⚠️  标题层级有跳跃（如H1直接到H3）")
            score -= 2
        
        print(f"  找到: {', '.join([f'H{h[0]}' for h in headings[:5]])}")
        return {'score': max(0, score), 'count': len(headings), 'h1_count': h1_count}
    
    def check_faq_structured_data(self, soup):
        """检查FAQ/QA结构化数据（AI优先引用的格式）"""
        print("\n📋 检查2: FAQ/QA结构化数据")
        
        # 检查JSON-LD中的FAQPage
        faq_schemas = []
        for script in soup.find_all('script', type='application/ld+json'):
            try:
                data = json.loads(script.string)
                if isinstance(data, list):
                    for item in data:
                        if item.get('@type') == 'FAQPage':
                            faq_schemas.append(item)
                elif data.get('@type') == 'FAQPage':
                    faq_schemas.append(data)
            except:
                pass
        
        # 检查HTML中的FAQ结构
        faq_elements = soup.find_all(class_=re.compile(r'faq|qa|question|answer', re.I))
        
        if faq_schemas:
            print(f"  ✅ 找到{len(faq_schemas)}个FAQPage结构化数据")
            for faq in faq_schemas:
                questions = faq.get('mainEntity', [])
                print(f"     - 包含{len(questions)}个问答对")
            return {'score': 15, 'count': len(faq_schemas), 'questions': sum(len(f.get('mainEntity', [])) for f in faq_schemas)}
        elif faq_elements:
            print(f"  ⚠️  找到{len(faq_elements)}个FAQ元素，但缺少结构化数据")
            print("     建议: 添加JSON-LD格式的FAQPage Schema")
            return {'score': 8, 'count': len(faq_elements), 'needs_schema': True}
        else:
            print("  ❌ 未找到FAQ结构化数据")
            print("     建议: 添加FAQPage Schema Markup，AI会优先引用FAQ内容")
            return {'score': 0, 'needs_schema': True, 'recommendation': '添加FAQPage结构化数据'}
    
    def check_eeat_signals(self, soup, url):
        """检查E-E-A-T信号（Experience, Expertise, Authoritativeness, Trustworthiness）"""
        print("\n📋 检查3: E-E-A-T信号（专业性、权威性、可信度）")
        
        score = 0
        signals = []
        
        # 检查是否有作者信息
        author = soup.find(class_=re.compile(r'author|byline', re.I))
        if author:
            print("  ✅ 找到作者信息")
            score += 5
            signals.append('author')
        else:
            print("  ⚠️  未找到作者信息")
        
        # 检查是否有发布日期/更新日期
        date = soup.find(class_=re.compile(r'date|time|published', re.I))
        if not date:
            # 也检查 <time> 标签
            date = soup.find('time')
        if date:
            print("  ✅ 找到发布日期")
            score += 5
            signals.append('date')
        else:
            print("  ⚠️  未找到发布日期")
        
        # 检查是否有关于我们/团队介绍
        about_links = soup.find_all('a', string=re.compile(r'关于|about|团队|team', re.I))
        if about_links:
            print("  ✅ 找到关于页面链接")
            score += 3
            signals.append('about')
        
        # 检查是否有联系方式
        contact_links = soup.find_all('a', string=re.compile(r'联系|contact|邮箱|email', re.I))
        if contact_links:
            print("  ✅ 找到联系方式")
            score += 2
            signals.append('contact')
        
        # 检查是否有参考文献/外部链接
        external_links = [a for a in soup.find_all('a', href=True) if 'uam.city' not in a['href']]
        if len(external_links) > 3:
            print(f"  ✅ 找到{len(external_links)}个外部链接（参考文献）")
            score += 5
            signals.append('external_links')
        
        print(f"  E-E-A-T评分: {score}/20")
        return {'score': score, 'max': 20, 'signals': signals}
    
    def check_ai_readability(self, soup):
        """检查AI可读性（内容是否易被AI理解和提取）"""
        print("\n📋 检查4: AI内容可读性")
        
        # 提取纯文本内容
        content = soup.get_text()
        
        # 对于中文内容，使用字符数估算词数（中文约等于 1.5 倍英文词）
        # 300 英文词 ≈ 500 中文字符；1000 英文词 ≈ 1500 中文字符
        char_count = len(content)
        word_count_approx = char_count / 1.5  # 近似词数
        
        print(f"  字符数: {char_count}, 估算词数: {word_count_approx:.0f}")
        
        if word_count_approx < 300:
            print(f"  ⚠️  内容较少（估算 {word_count_approx:.0f} 词），AI可能认为内容不完整")
            score = 5
        elif word_count_approx < 1000:
            print(f"  ✅ 内容长度适中（估算 {word_count_approx:.0f} 词）")
            score = 10
        else:
            print(f"  ✅ 内容丰富（估算 {word_count_approx:.0f} 词）")
            score = 15
        
        # 检查是否有列表、表格等结构化内容（AI易理解）
        lists = soup.find_all(['ul', 'ol', 'table'])
        if lists:
            print(f"  ✅ 找到{len(lists)}个结构化元素（列表/表格）")
            score += 3
        
        # 检查段落长度（过长段落AI理解困难）
        paragraphs = soup.find_all('p')
        avg_length = sum(len(p.get_text()) for p in paragraphs) / max(len(paragraphs), 1)
        if avg_length > 200:
            print(f"  ⚠️  段落平均长度{avg_length:.0f}字符，建议拆分")
            score -= 2
        else:
            print(f"  ✅ 段落长度适中（平均{avg_length:.0f}字符）")
        
        return {'score': max(0, score), 'word_count': int(word_count_approx), 'structured_elements': len(lists)}
    
    def check_schema_markup(self, soup):
        """检查Schema Markup完整性"""
        print("\n📋 检查5: Schema Markup（结构化数据）")
        
        schemas = []
        for script in soup.find_all('script', type='application/ld+json'):
            try:
                data = json.loads(script.string)
                if isinstance(data, list):
                    schemas.extend(data)
                else:
                    schemas.append(data)
            except:
                pass
        
        if not schemas:
            print("  ❌ 未找到任何Schema Markup")
            print("     建议: 添加WebSite, Organization, Article等Schema")
            return {'score': 0, 'count': 0, 'recommendation': '添加Schema Markup'}
        
        schema_types = [s.get('@type') for s in schemas if s.get('@type')]
        print(f"  ✅ 找到{len(schemas)}个Schema Markup")
        print(f"     类型: {', '.join(set(schema_types))}")
        
        # 评分：基础分 + 类型奖励
        score = 10
        if 'WebSite' in schema_types:
            score += 3
        if 'Organization' in schema_types:
            score += 3
        if 'Article' in schema_types or 'NewsArticle' in schema_types:
            score += 4
        if 'FAQPage' in schema_types:
            score += 5
        
        return {'score': min(25, score), 'count': len(schemas), 'types': list(set(schema_types))}
    
    def check_internal_linking(self, soup, base_url):
        """检查内部链接结构（AI理解网站架构的关键）"""
        print("\n📋 检查6: 内部链接结构")
        
        links = soup.find_all('a', href=True)
        internal_links = [a for a in links if 'uam.city' in a['href'] or a['href'].startswith('/')]
        
        print(f"  ✅ 找到{len(internal_links)}个内部链接")
        
        # 检查是否有面包屑导航
        breadcrumb = soup.find(class_=re.compile(r'breadcrumb', re.I))
        if breadcrumb:
            print("  ✅ 找到面包屑导航")
            score = 15
        else:
            print("  ⚠️  未找到面包屑导航")
            score = 10
        
        # 检查链接文本是否描述性（非"点击这里"）
        generic_texts = ['点击这里', 'click here', '查看更多', '更多']
        generic_links = [l for l in internal_links if l.get_text().strip().lower() in [t.lower() for t in generic_texts]]
        if generic_links:
            print(f"  ⚠️  找到{len(generic_links)}个通用链接文本（建议更具体化）")
            score -= 3
        
        return {'score': max(0, score), 'internal_links': len(internal_links), 'breadcrumb': bool(breadcrumb)}
    
    def check_image_alt(self, soup):
        """检查图片alt属性（AI可理解图片内容）"""
        print("\n📋 检查7: 图片Alt属性")
        
        images = soup.find_all('img')
        if not images:
            print("  ℹ️  未找到图片")
            return {'score': 10, 'count': 0}
        
        with_alt = [img for img in images if img.get('alt') and img.get('alt').strip()]
        without_alt = [img for img in images if not img.get('alt') or not img.get('alt').strip()]
        
        print(f"  📊 图片总数: {len(images)}")
        print(f"  ✅ 有Alt属性: {len(with_alt)}")
        print(f"  ❌ 缺少Alt属性: {len(without_alt)}")
        
        score = 10
        if len(without_alt) == 0:
            score = 15
        elif len(without_alt) > len(images) / 2:
            score = 5
        
        return {'score': score, 'total': len(images), 'with_alt': len(with_alt), 'without_alt': len(without_alt)}
    
    def check_crawlability(self, response):
        """检查AI爬虫可访问性"""
        print("\n📋 检查8: AI爬虫可访问性")
        
        score = 10
        
        # 检查响应时间
        if response.elapsed.total_seconds() > 3:
            print(f"  ⚠️  响应时间较慢（{response.elapsed.total_seconds():.2f}秒）")
            score -= 3
        else:
            print(f"  ✅ 响应时间正常（{response.elapsed.total_seconds():.2f}秒）")
        
        # 检查是否有robots.txt阻止AI爬虫
        # 注意：这部分需要额外请求/robots.txt
        
        return {'score': max(0, score), 'response_time': response.elapsed.total_seconds()}
    
    def generate_report(self):
        """生成GEO诊断报告"""
        print(f"\n{'='*60}")
        print("GEO诊断报告")
        print('='*60)
        
        total_score = 0
        max_score = 0
        
        for result in self.results:
            print(f"\n📄 {result['url']}")
            print('-'*60)
            
            page_score = 0
            for check_name, check_result in result['checks'].items():
                score = check_result.get('score', 0)
                max_score_for_check = {
                    'heading_structure': 10,
                    'faq_structured_data': 15,
                    'eeat_signals': 20,
                    'ai_readability': 18,
                    'schema_markup': 25,
                    'internal_linking': 15,
                    'image_alt': 15,
                    'crawlability': 10
                }.get(check_name, 10)
                
                page_score += score
                max_score += max_score_for_check
                
                print(f"  {check_name}: {score}/{max_score_for_check}")
            
            total_score += page_score
        
        # 计算总分
        final_score = int((total_score / max_score) * 100) if max_score > 0 else 0
        
        print(f"\n{'='*60}")
        print(f"GEO总分: {final_score}/100")
        print('='*60)
        
        if final_score >= 80:
            print("✅ GEO优化优秀！AI搜索引擎会优先引用您的内容。")
        elif final_score >= 60:
            print("⚠️  GEO优化一般，建议改进。")
        else:
            print("❌ GEO优化不足，AI很难理解和引用您的内容。")
        
        # 保存报告
        report = {
            'timestamp': datetime.now().isoformat(),
            'pages': self.results,
            'total_score': final_score
        }
        
        with open('geo_diagnostics_report.json', 'w', encoding='utf-8') as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
        
        print(f"\n📊 详细报告已保存至: geo_diagnostics_report.json")
        
        return final_score

if __name__ == '__main__':
    import sys
    
    base_url = sys.argv[1] if len(sys.argv) > 1 else 'https://uam.city'
    
    print(f"开始GEO诊断: {base_url}")
    print("=" * 60)
    
    diagnostics = GEODiagnostics(base_url)
    
    # 检查主要页面
    pages_to_check = ['/', '/policy', '/technology', '/enterprise', '/report', '/qa/', '/search', '/calendar']
    
    for page in pages_to_check:
        diagnostics.check_page(page)
    
    # 生成报告
    score = diagnostics.generate_report()
    
    print(f"\n🎯 GEO优化建议:")
    print("  1. 添加FAQPage结构化数据（AI优先引用）")
    print("  2. 完善E-E-A-T信号（作者、日期、参考文献）")
    print("  3. 添加Schema Markup（WebSite, Organization, Article）")
    print("  4. 优化标题层级结构（H1-H6）")
    print("  5. 为所有图片添加描述性Alt属性")
    
    sys.exit(0 if score >= 60 else 1)
