import json
from pathlib import Path
from difflib import SequenceMatcher
import flet as ft

def text_similarity(text1, text2):
    if not text1 and not text2:
        return 1.0
    if not text1 or not text2:
        return 0.0
    return SequenceMatcher(None, text1.lower(), text2.lower()).ratio()

def calculate_card_similarity(card1, card2):
    summary1 = card1.get("summary", "")
    summary2 = card2.get("summary", "")
    summary_sim = text_similarity(summary1, summary2)
    
    points1 = " ".join(card1.get("key_points", []))
    points2 = " ".join(card2.get("key_points", []))
    points_sim = text_similarity(points1, points2)
    
    return summary_sim * 0.6 + points_sim * 0.4

def load_all_cards():
    """加载所有书籍的所有卡片"""
    all_cards = []
    books_dir = Path("books")
    
    if not books_dir.exists():
        return all_cards
    
    for book_path in books_dir.iterdir():
        if not book_path.is_dir():
            continue
        
        cards_path = book_path / "cards"
        if not cards_path.exists():
            continue
        
        info_path = book_path / "info.json"
        book_title = book_path.name
        if info_path.exists():
            with open(info_path, 'r', encoding='utf-8') as f:
                info = json.load(f)
                book_title = info.get("title", book_path.name)
        
        for card_file in cards_path.glob("*.json"):
            with open(card_file, 'r', encoding='utf-8') as f:
                card_data = json.load(f)
                card_data["_book_title"] = book_title
                card_data["_filepath"] = card_file
                card_data["_book_path"] = book_path
                all_cards.append(card_data)
    
    return all_cards

def find_duplicates(cards, threshold=0.70):
    """找出相似度超过阈值的卡片对"""
    duplicates = []
    n = len(cards)
    
    for i in range(n):
        for j in range(i + 1, n):
            if cards[i].get("type") != cards[j].get("type"):
                continue
            
            sim = calculate_card_similarity(cards[i], cards[j])
            if sim >= threshold:
                duplicates.append({
                    "card1": cards[i],
                    "card2": cards[j],
                    "similarity": sim
                })
    
    return duplicates

def format_card_preview(card):
    card_type = card.get("type", "卡片")
    title = card.get("title", "未知")
    summary = card.get("summary", "无摘要")[:80]
    key_points = card.get("key_points", [])
    
    lines = [
        f"【{card_type}】{title}",
        f"摘要：{summary}",
    ]
    if key_points:
        lines.append(f"关键点：{'、'.join(key_points[:3])}")
    
    return "\n".join(lines)

def main(page: ft.Page):
    page.title = "重复卡片清理工具"
    page.theme_mode = ft.ThemeMode.DARK
    page.window_width = 1000
    page.window_height = 800
    page.padding = 20
    
    all_cards = load_all_cards()
    duplicates = find_duplicates(all_cards, threshold=0.70)
    
    current_index = 0
    total = len(duplicates)
    
    if total == 0:
        page.add(ft.Text("✅ 没有发现重复卡片", size=20, color=ft.colors.GREEN_400))
        page.update()
        return
    
    # 显示区域
    card1_preview = ft.Text(selectable=True, size=12)
    card2_preview = ft.Text(selectable=True, size=12)
    similarity_text = ft.Text(size=14, weight=ft.FontWeight.BOLD)
    progress_text = ft.Text(size=12)
    
    def update_display():
        nonlocal current_pair
        if current_index >= total:
            page.clean()
            page.add(ft.Text("✅ 所有重复已处理完成", size=20, color=ft.colors.GREEN_400))
            page.update()
            return
        
        current_pair = duplicates[current_index]
        
        card1 = current_pair["card1"]
        card2 = current_pair["card2"]
        sim = current_pair["similarity"]
        
        card1_preview.value = format_card_preview(card1)
        card2_preview.value = format_card_preview(card2)
        
        sim_color = ft.colors.RED_400 if sim >= 0.95 else ft.colors.ORANGE_400
        similarity_text.value = f"相似度：{sim*100:.1f}%"
        similarity_text.color = sim_color
        
        progress_text.value = f"第 {current_index + 1} / {total} 对"
        page.update()
    
    def keep_first(e):
        card2_path = current_pair["card2"]["_filepath"]
        card2_path.unlink()
        page.show_snack_bar(ft.SnackBar(content=ft.Text(f"删除: {current_pair['card2'].get('title')}")))
        next_pair()
    
    def keep_second(e):
        card1_path = current_pair["card1"]["_filepath"]
        card1_path.unlink()
        page.show_snack_bar(ft.SnackBar(content=ft.Text(f"删除: {current_pair['card1'].get('title')}")))
        next_pair()
    
    def merge(e):
        card1 = current_pair["card1"]
        card2 = current_pair["card2"]
        
        len1 = len(card1.get("summary", "")) + len(" ".join(card1.get("key_points", [])))
        len2 = len(card2.get("summary", "")) + len(" ".join(card2.get("key_points", [])))
        
        keep_card = card1 if len1 >= len2 else card2
        delete_card = card2 if len1 >= len2 else card1
        
        delete_card["_filepath"].unlink()
        page.show_snack_bar(ft.SnackBar(content=ft.Text(f"合并保留: {keep_card.get('title')}")))
        next_pair()
    
    def skip(e):
        next_pair()
    
    def next_pair():
        nonlocal current_index
        current_index += 1
        update_display()
    
    current_pair = duplicates[0]
    
    # 布局
    page.add(
        ft.Column([
            ft.Text("🔍 重复卡片清理", size=24, weight=ft.FontWeight.BOLD),
            ft.Text(f"发现 {total} 对重复卡片", size=14, color=ft.colors.GREY_400),
            ft.Divider(),
            ft.Row([
                ft.Container(
                    content=ft.Column([
                        ft.Text("📝 卡片 A", weight=ft.FontWeight.BOLD, size=14),
                        card1_preview,
                    ], spacing=10),
                    bgcolor=ft.colors.GREY_800,
                    padding=15,
                    border_radius=10,
                    expand=True,
                ),
                ft.Container(
                    content=ft.Column([
                        ft.Text("📝 卡片 B", weight=ft.FontWeight.BOLD, size=14),
                        card2_preview,
                    ], spacing=10),
                    bgcolor=ft.colors.GREY_800,
                    padding=15,
                    border_radius=10,
                    expand=True,
                ),
            ], spacing=20),
            ft.Container(height=10),
            ft.Row([similarity_text], alignment=ft.MainAxisAlignment.CENTER),
            ft.Divider(),
            ft.Row([
                ft.ElevatedButton("保留左边", on_click=keep_first, icon=ft.icons.DELETE),
                ft.ElevatedButton("保留右边", on_click=keep_second, icon=ft.icons.DELETE),
                ft.ElevatedButton("合并（保留更丰富）", on_click=merge, icon=ft.icons.MERGE_TYPE),
                ft.OutlinedButton("跳过", on_click=skip, icon=ft.icons.SKIP_NEXT),
            ], alignment=ft.MainAxisAlignment.CENTER, spacing=20),
            ft.Container(height=10),
            ft.Row([progress_text], alignment=ft.MainAxisAlignment.CENTER),
        ], spacing=15, expand=True),
    )
    
    update_display()

if __name__ == "__main__":
    ft.app(target=main)