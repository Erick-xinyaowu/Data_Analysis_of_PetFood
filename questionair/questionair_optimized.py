"""
麦富迪宠物食品消费者行为与偏好调研问卷 - 自动化填写脚本 (修正版)
基于实际问卷结构优化，正确处理动态题号和跳转逻辑
"""

import time
import random
from playwright.sync_api import sync_playwright
from typing import Dict, List

# ==================== 配置区 ====================
SURVEY_URL = "https://v.wjx.cn/vm/h947FRv.aspx"
TOTAL_SUBMISSIONS = 96 # 计划填写的份数
HEADLESS = False  # 设为 True 可以无头模式运行

# ==================== 人口统计分布表 ====================
# 基于提供的100人样本分布表
DEMOGRAPHIC_PROFILES = [
    # 18岁及以下 (5人)
    {"age": 0, "city": 0, "occupation": 0, "income": 1, "count": 1},
    {"age": 0, "city": 1, "occupation": 0, "income": 0, "count": 2},
    {"age": 0, "city": 2, "occupation": 0, "income": 0, "count": 1},
    {"age": 0, "city": 3, "occupation": 0, "income": 0, "count": 1},
    
    # 19-25岁 (35人)
    {"age": 1, "city": 0, "occupation": 0, "income": 0, "count": 3},
    {"age": 1, "city": 0, "occupation": 3, "income": 1, "count": 2},
    {"age": 1, "city": 0, "occupation": 1, "income": 1, "count": 2},
    {"age": 1, "city": 1, "occupation": 0, "income": 0, "count": 5},
    {"age": 1, "city": 1, "occupation": 3, "income": 1, "count": 2},
    {"age": 1, "city": 1, "occupation": 1, "income": 1, "count": 3},
    {"age": 1, "city": 2, "occupation": 0, "income": 0, "count": 4},
    {"age": 1, "city": 2, "occupation": 2, "income": 1, "count": 2},
    {"age": 1, "city": 2, "occupation": 1, "income": 1, "count": 3},
    {"age": 1, "city": 3, "occupation": 0, "income": 0, "count": 5},
    {"age": 1, "city": 3, "occupation": 2, "income": 1, "count": 2},
    {"age": 1, "city": 3, "occupation": 1, "income": 0, "count": 2},
    
    # 26-35岁 (40人)
    {"age": 2, "city": 0, "occupation": 1, "income": 2, "count": 3},
    {"age": 2, "city": 0, "occupation": 3, "income": 3, "count": 2},
    {"age": 2, "city": 0, "occupation": 2, "income": 3, "count": 2},
    {"age": 2, "city": 0, "occupation": 5, "income": 1, "count": 1},
    {"age": 2, "city": 1, "occupation": 1, "income": 2, "count": 6},
    {"age": 2, "city": 1, "occupation": 3, "income": 2, "count": 3},
    {"age": 2, "city": 1, "occupation": 2, "income": 2, "count": 2},
    {"age": 2, "city": 1, "occupation": 5, "income": 1, "count": 1},
    {"age": 2, "city": 2, "occupation": 1, "income": 2, "count": 4},
    {"age": 2, "city": 2, "occupation": 3, "income": 1, "count": 3},
    {"age": 2, "city": 2, "occupation": 2, "income": 2, "count": 2},
    {"age": 2, "city": 2, "occupation": 5, "income": 0, "count": 1},
    {"age": 2, "city": 3, "occupation": 1, "income": 1, "count": 4},
    {"age": 2, "city": 3, "occupation": 3, "income": 0, "count": 3},
    {"age": 2, "city": 3, "occupation": 2, "income": 1, "count": 2},
    {"age": 2, "city": 3, "occupation": 5, "income": 0, "count": 1},
    
    # 36-45岁 (15人)
    {"age": 3, "city": 0, "occupation": 1, "income": 4, "count": 1},
    {"age": 3, "city": 0, "occupation": 2, "income": 3, "count": 1},
    {"age": 3, "city": 0, "occupation": 3, "income": 3, "count": 1},
    {"age": 3, "city": 1, "occupation": 1, "income": 3, "count": 2},
    {"age": 3, "city": 1, "occupation": 2, "income": 3, "count": 1},
    {"age": 3, "city": 1, "occupation": 3, "income": 2, "count": 2},
    {"age": 3, "city": 2, "occupation": 1, "income": 2, "count": 2},
    {"age": 3, "city": 2, "occupation": 2, "income": 2, "count": 1},
    {"age": 3, "city": 2, "occupation": 3, "income": 1, "count": 1},
    {"age": 3, "city": 3, "occupation": 1, "income": 1, "count": 1},
    {"age": 3, "city": 3, "occupation": 2, "income": 1, "count": 1},
    {"age": 3, "city": 3, "occupation": 3, "income": 0, "count": 1},
    
    # 46岁及以上 (5人)
    {"age": 4, "city": 0, "occupation": 4, "income": 0, "count": 1},
    {"age": 4, "city": 1, "occupation": 4, "income": 0, "count": 1},
    {"age": 4, "city": 2, "occupation": 4, "income": 0, "count": 1},
    {"age": 4, "city": 3, "occupation": 4, "income": 0, "count": 2},
]

# User Agent 池
USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
]

# ==================== 辅助函数 ====================

def generate_profile_pool() -> List[Dict]:
    """根据分布表生成100个人口统计档案池"""
    pool = []
    for profile in DEMOGRAPHIC_PROFILES:
        for _ in range(profile["count"]):
            pool.append({
                "age": profile["age"],
                "city": profile["city"],
                "occupation": profile["occupation"],
                "income": profile["income"],
            })
    random.shuffle(pool)
    return pool


def get_gender(profile: Dict) -> int:
    """根据档案生成性别（女性55%）"""
    return 1 if random.random() < 0.55 else 0  # 1=女, 0=男


def get_pet_types(gender: int) -> List[int]:
    """生成宠物类型（多选）- 女性更倾向于养猫"""
    pets = []
    cat_prob = 0.75 if gender == 1 else 0.65
    if random.random() < cat_prob:
        pets.append(0)  # 猫
    if random.random() < 0.60:
        pets.append(1)  # 狗
    if random.random() < 0.10:
        pets.append(2)  # 其他
    if not pets:
        pets.append(random.choice([0, 1]))
    return pets


def should_buy_pet_food(profile: Dict) -> bool:
    """判断是否购买过宠物食品（85%）"""
    base_prob = 0.85
    if profile["age"] == 4:
        base_prob -= 0.20
    if profile["city"] == 3:
        base_prob -= 0.10
    if profile["income"] == 0:
        base_prob -= 0.10
    return random.random() < max(0.5, base_prob)


def human_delay(min_sec: float = 0.5, max_sec: float = 2.0):
    """模拟人类操作延迟"""
    time.sleep(random.uniform(min_sec, max_sec))


def click_radio_by_name(page, name: str, index: int):
    """通过name属性点击单选按钮"""
    try:
        # 使用ID定位更准确
        radio_id = f"{name}_{index + 1}"
        # 点击对应的label或wrapper
        page.locator(f"label[for='{radio_id}'], div[for='{radio_id}']").click()
        human_delay(0.5, 1.0)
    except Exception as e:
        print(f"  警告: 点击单选按钮失败 {name}_{index}: {e}")


def click_checkbox_by_name(page, name: str, indices: List[int]):
    """通过name属性点击多选框"""
    for index in indices:
        try:
            checkbox_id = f"{name}_{index + 1}"
            page.locator(f"label[for='{checkbox_id}'], div[for='{checkbox_id}']").click()
            human_delay(0.3, 0.7)
        except Exception as e:
            print(f"  警告: 点击多选框失败 {name}_{index}: {e}")


# ==================== 主填写逻辑 ====================

def fill_survey(profile: Dict, submission_num: int):
    """填写一份问卷"""
    
    with sync_playwright() as p:
        user_agent = random.choice(USER_AGENTS)
        
        browser = p.chromium.launch(
            headless=HEADLESS,
            args=['--disable-blink-features=AutomationControlled']
        )
        
        context = browser.new_context(
            viewport={'width': random.randint(1280, 1920), 'height': random.randint(800, 1080)},
            user_agent=user_agent,
            locale='zh-CN',
        )
        
        page = context.new_page()
        page.add_init_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined});")
        
        try:
            print(f"\n[{submission_num}] 开始填写问卷...")
            print(f"  档案: 年龄{profile['age']}, 城市{profile['city']}, 职业{profile['occupation']}, 收入{profile['income']}")
            
            page.goto(SURVEY_URL, wait_until='networkidle')
            human_delay(2, 4)
            
            # Q1: 成员序号（始终选择"3"）
            print("  [Q1] 成员序号: 1")
            click_radio_by_name(page, "q1", 0)  # 索引2 = 选项3
            
            # Q2: 性别
            gender = get_gender(profile)
            print(f"  [Q2] 性别: {'女' if gender == 1 else '男'}")
            click_radio_by_name(page, "q2", gender)
            
            # Q3: 年龄
            print(f"  [Q3] 年龄: {profile['age']}")
            click_radio_by_name(page, "q3", profile['age'])
            
            # Q4: 城市
            print(f"  [Q4] 城市: {profile['city']}")
            click_radio_by_name(page, "q4", profile['city'])
            
            # Q5: 职业
            print(f"  [Q5] 职业: {profile['occupation']}")
            click_radio_by_name(page, "q5", profile['occupation'])
            
            # Q6: 月收入
            print(f"  [Q6] 收入: {profile['income']}")
            click_radio_by_name(page, "q6", profile['income'])
            
            # Q7: 宠物类型（多选）
            pet_types = get_pet_types(gender)
            print(f"  [Q7] 宠物类型: {pet_types}")
            click_checkbox_by_name(page, "q7", pet_types)
            
            # Q8: 是否购买过宠物食品（关键分支）
            has_bought = should_buy_pet_food(profile)
            print(f"  [Q8] 是否购买过宠物食品: {'是' if has_bought else '否'}")
            
            if not has_bought:
                # 选择"否" (index=1)
                click_radio_by_name(page, "q8", 1)
                human_delay(1.0, 2.0)
                
                # Q9: 未购买原因（多选）
                # 根据收入决定原因
                if profile["income"] <= 1:
                    reasons = [0]  # 价格偏高
                    if random.random() < 0.3:
                        reasons.append(1)  # 安全性疑虑
                else:
                    reasons = [1] if random.random() < 0.6 else [0]
                
                print(f"  [Q9] 未购买原因: {reasons}")
                click_checkbox_by_name(page, "q9", reasons)
                
            else:
                # 选择"是" (index=0)
                click_radio_by_name(page, "q8", 0)
                human_delay(1.0, 2.0)
                
                # Q9: 了解渠道（多选）
                info_channels = []
                channel_probs = [0.80, 0.70, 0.30, 0.50, 0.40, 0.20]
                if profile["age"] <= 1:  # 年轻人更倾向社交媒体
                    channel_probs[1] += 0.15
                for idx, prob in enumerate(channel_probs):
                    if random.random() < prob:
                        info_channels.append(idx)
                if not info_channels:
                    info_channels.append(0)
                print(f"  [Q10] 了解渠道数量: {len(info_channels)}")
                click_checkbox_by_name(page, "q10", info_channels)
                
                # Q10: 购买渠道（多选）
                purchase_channels = [0]  # 至少选线上电商
                if random.random() < 0.40:
                    purchase_channels.append(1)  # 线下专卖店
                if random.random() < 0.35:
                    purchase_channels.append(4)  # 社群团购
                print(f"  [Q11] 购买渠道数量: {len(purchase_channels)}")
                click_checkbox_by_name(page, "q11", purchase_channels)
                
                # Q11: 关注因素（多选）
                concern_factors = [0]  # 成分安全
                if profile["income"] <= 1:
                    concern_factors.append(1)  # 价格
                if random.random() < 0.60:
                    concern_factors.append(3)  # 适口性
                print(f"  [Q12] 关注因素数量: {len(concern_factors)}")
                click_checkbox_by_name(page, "q12", concern_factors)
                
                # Q12: 主粮规格倾向（多选）
                if profile["income"] >= 3:
                    package_prefs = [1, 2] if random.random() < 0.5 else [1]
                else:
                    package_prefs = [0, 1] if random.random() < 0.3 else [1]
                print(f"  [Q13] 主粮规格: {package_prefs}")
                click_checkbox_by_name(page, "q13", package_prefs)
                
                # Q13: 最常购买价格
                if profile["income"] >= 3:
                    price_idx = random.choices([1, 2, 3], weights=[20, 65, 15])[0]
                else:
                    price_idx = random.choices([0, 1, 2], weights=[30, 50, 20])[0]
                print(f"  [Q14] 价格范围: {price_idx}")
                click_radio_by_name(page, "q14", price_idx)
                
                # Q14: 是否购买过麦富迪（第二个分支）
                is_myfoodie = random.random() < 0.225
                print(f"  [Q15] 是否购买过麦富迪: {'是' if is_myfoodie else '否'}")
                
                if is_myfoodie:
                    # 选择"是"
                    click_radio_by_name(page, "q15", 0)
                    human_delay(1.0, 2.0)
                    
                    # Q15: 最近购买时间（R）
                    recency = random.choices([0, 1, 2, 3], weights=[50, 30, 15, 5])[0]
                    print(f"  [Q16] 最近购买时间: {recency}")
                    click_radio_by_name(page, "q16", recency)
                    
                    # Q16: 购买频次（F）
                    if recency == 0:
                        frequency = random.choices([0, 1, 2, 3], weights=[20, 60, 15, 5])[0]
                    else:
                        frequency = random.choices([0, 1, 2, 3], weights=[10, 50, 30, 10])[0]
                    print(f"  [Q17] 购买频次: {frequency}")
                    click_radio_by_name(page, "q17", frequency)
                    
                    # Q17: 最近购买金额（M）
                    if frequency <= 1:
                        amount = random.choices([0, 1, 2], weights=[35, 50, 15])[0]
                    else:
                        amount = random.choices([1, 2, 3], weights=[40, 45, 15])[0]
                    print(f"  [Q18] 购买金额: {amount}")
                    click_radio_by_name(page, "q18", amount)
                    
                    # Q18: 最喜欢产品类型（多选）
                    product_types = [0]  # 干粮
                    if 0 in pet_types:  # 猫主更倾向湿粮
                        if random.random() < 0.85:
                            product_types.append(1)
                    else:
                        if random.random() < 0.70:
                            product_types.append(1)
                    if random.random() < 0.40:
                        product_types.append(2)  # 零食
                    print(f"  [Q19] 产品类型数量: {len(product_types)}")
                    click_checkbox_by_name(page, "q19", product_types)
                    
                else:
                    # 选择"否"
                    click_radio_by_name(page, "q15", 1)
                    human_delay(1.0, 2.0)
                    
                    # Q19: 未购买麦富迪原因（多选）
                    no_mfy_reasons = [0]  # 不了解品牌
                    if random.random() < 0.40:
                        no_mfy_reasons.append(1)  # 偏好其他品牌
                    print(f"  [Q20] 未购买麦富迪原因数量: {len(no_mfy_reasons)}")
                    click_checkbox_by_name(page, "q20", no_mfy_reasons)
            
            # 提交问卷
            print("  [提交] 滚动到底部...")
            page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
            human_delay(2, 3)
            
            print("  [提交] 点击提交按钮...")
            submit_btn = page.locator("#ctlNext")
            if submit_btn.count() > 0:
                submit_btn.click()
                human_delay(2, 3)
                print(f"✅ [{submission_num}] 成功提交！")
            else:
                print(f"⚠️  [{submission_num}] 未找到提交按钮")
            
        except Exception as e:
            print(f"❌ [{submission_num}] 填写出错: {e}")
            import traceback
            traceback.print_exc()
        
        finally:
            human_delay(1, 2)
            browser.close()


# ==================== 主程序 ====================

def main():
    """主程序入口"""
    print("=" * 60)
    print("麦富迪宠物食品消费者调研问卷 - 自动化填写脚本 (修正版)")
    print("=" * 60)
    print(f"计划提交份数: {TOTAL_SUBMISSIONS}")
    print(f"问卷地址: {SURVEY_URL}")
    print("=" * 60)
    
    profile_pool = generate_profile_pool()
    print(f"✅ 已生成 {len(profile_pool)} 个人口统计档案")
    
    if not HEADLESS:
        input("\n按 Enter 键开始填写...")
    
    for i in range(min(TOTAL_SUBMISSIONS, len(profile_pool))):
        profile = profile_pool[i]
        
        print(f"\n{'='*60}")
        print(f"正在填写第 {i+1}/{TOTAL_SUBMISSIONS} 份问卷")
        print(f"{'='*60}")
        
        fill_survey(profile, i+1)
        
        if i < TOTAL_SUBMISSIONS - 1:
            wait_time = random.randint(45, 120)
            print(f"\n⏳ 休眠 {wait_time} 秒...")
            time.sleep(wait_time)
    
    print("\n" + "=" * 60)
    print("✅ 所有问卷填写完成！")
    print("=" * 60)


if __name__ == "__main__":
    main()
