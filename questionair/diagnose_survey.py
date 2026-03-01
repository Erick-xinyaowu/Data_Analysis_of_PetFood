"""
问卷HTML结构诊断脚本
用于检查问卷星的实际HTML结构，以便调整选择器
"""

import time
from playwright.sync_api import sync_playwright

SURVEY_URL = "https://v.wjx.cn/vm/h947FRv.aspx"

def diagnose_survey_structure():
    """诊断问卷的HTML结构"""
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        )
        
        page = context.new_page()
        page.add_init_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined});")
        
        try:
            print("正在访问问卷...")
            page.goto(SURVEY_URL, wait_until='networkidle')
            time.sleep(3)
            
            print("\n" + "="*60)
            print("HTML结构诊断报告")
            print("="*60)
            
            # 1. 检查所有题目容器
            print("\n【1】检查题目容器类型：")
            containers = [
                ".ui-field-contain",
                ".field",
                ".question",
                ".div_question",
                "[class*='question']",
            ]
            
            for selector in containers:
                count = page.locator(selector).count()
                print(f"  {selector}: {count} 个")
            
            # 2. 检查单选按钮
            print("\n【2】检查单选按钮类型：")
            radio_selectors = [
                ".ui-radio",
                "input[type='radio']",
                ".radio",
                "[class*='radio']",
            ]
            
            for selector in radio_selectors:
                count = page.locator(selector).count()
                print(f"  {selector}: {count} 个")
            
            # 3. 检查多选框
            print("\n【3】检查多选框类型：")
            checkbox_selectors = [
                ".ui-checkbox",
                "input[type='checkbox']",
                ".checkbox",
                "[class*='checkbox']",
            ]
            
            for selector in checkbox_selectors:
                count = page.locator(selector).count()
                print(f"  {selector}: {count} 个")
            
            # 4. 检查题目组
            print("\n【4】检查题目组类型：")
            group_selectors = [
                ".ui-controlgroup",
                ".field-label",
                ".div_table_radio_question",
                "[class*='controlgroup']",
            ]
            
            for selector in group_selectors:
                count = page.locator(selector).count()
                print(f"  {selector}: {count} 个")
            
            # 5. 获取第一个题目的详细结构
            print("\n【5】第一个题目（测谎题）的详细结构：")
            try:
                # 尝试不同的方式定位第一个题目
                first_question = page.locator(".ui-field-contain").first
                if first_question.count() > 0:
                    html = first_question.inner_html()
                    print(f"  HTML片段（前500字符）：\n{html[:500]}")
                else:
                    print("  未找到 .ui-field-contain")
            except Exception as e:
                print(f"  获取失败: {e}")
            
            # 6. 检查提交按钮
            print("\n【6】检查提交按钮：")
            submit_selectors = [
                "#ctlNext",
                "input[type='submit']",
                "button[type='submit']",
                ".submit",
                "[value='提交']",
            ]
            
            for selector in submit_selectors:
                count = page.locator(selector).count()
                if count > 0:
                    try:
                        text = page.locator(selector).first.inner_text()
                        print(f"  {selector}: {count} 个 - 文本: '{text}'")
                    except:
                        print(f"  {selector}: {count} 个")
            
            # 7. 保存完整HTML到文件
            print("\n【7】保存完整HTML到文件...")
            html_content = page.content()
            with open("survey_structure.html", "w", encoding="utf-8") as f:
                f.write(html_content)
            print("  ✅ 已保存到 survey_structure.html")
            
            # 8. 截图
            print("\n【8】保存页面截图...")
            page.screenshot(path="survey_screenshot.png", full_page=True)
            print("  ✅ 已保存到 survey_screenshot.png")
            
            print("\n" + "="*60)
            print("诊断完成！请查看上述信息以调整选择器。")
            print("="*60)
            
            input("\n按 Enter 键关闭浏览器...")
            
        except Exception as e:
            print(f"❌ 诊断出错: {e}")
            import traceback
            traceback.print_exc()
        
        finally:
            browser.close()


if __name__ == "__main__":
    diagnose_survey_structure()
