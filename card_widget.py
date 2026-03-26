from PyQt6.QtWidgets import QGraphicsWidget, QTextEdit, QVBoxLayout
from PyQt6.QtCore import Qt

class CardWidget(QGraphicsWidget):
    def __init__(self, card_data):
        super().__init__()
        self.card_data = card_data
        self.setLayout(QVBoxLayout())
        
        card_type = card_data.get("type", "📄")
        title = card_data.get("title", "未知")
        summary = card_data.get("summary", "")
        
        # 获取书本信息
        source = card_data.get("source", {})
        book_title = source.get("title", "未知书籍")
        
        # 根据类型选择颜色
        colors = {
            "角色卡": "#1e5f5f",
            "概念卡": "#5f3e1e", 
            "事件卡": "#1e3e5f",
            "观点卡": "#5f1e3e"
        }
        bg_color = colors.get(card_type, "#2d2d2d")
        
        # 标题栏（带书本来源）
        title_text = QTextEdit()
        title_text.setPlainText(f"{card_type}：{title}\n📖 {book_title}")
        title_text.setReadOnly(True)
        title_text.setMaximumHeight(65)
        title_text.setStyleSheet(f"""
            background: {bg_color};
            color: white;
            font-weight: bold;
            font-size: 11pt;
            border: none;
        """)
        
        # 内容
        content_text = QTextEdit()
        content_text.setPlainText(summary)
        content_text.setReadOnly(True)
        content_text.setMaximumHeight(90)
        content_text.setStyleSheet("""
            background: #2d2d2d;
            color: #e0e0e0;
            font-size: 10pt;
            border: none;
        """)
        
        self.layout().addItem(title_text)
        self.layout().addItem(content_text)
        
        # 关键点
        if "key_points" in card_data and card_data["key_points"]:
            points = card_data["key_points"][:3]
            points_text = QTextEdit()
            points_text.setPlainText("🔹 " + "\n🔹 ".join(points))
            points_text.setReadOnly(True)
            points_text.setMaximumHeight(75)
            points_text.setStyleSheet("""
                background: #3d3d3d;
                color: #bbb;
                font-size: 9pt;
                border: none;
            """)
            self.layout().addItem(points_text)
        
        # 概念卡专用：例子
        if card_type == "概念卡" and "example" in card_data:
            example_text = QTextEdit()
            example_text.setPlainText(f"📌 例子：{card_data['example']}")
            example_text.setReadOnly(True)
            example_text.setMaximumHeight(55)
            example_text.setStyleSheet("""
                background: #3d3d3d;
                color: #aaa;
                font-size: 9pt;
                border: none;
            """)
            self.layout().addItem(example_text)
        
        # 角色卡专用：引用
        if card_type == "角色卡" and "quote" in card_data:
            quote = card_data["quote"]
            if len(quote) > 70:
                quote = quote[:67] + "..."
            quote_text = QTextEdit()
            quote_text.setPlainText(f"💬 \"{quote}\"")
            quote_text.setReadOnly(True)
            quote_text.setMaximumHeight(55)
            quote_text.setStyleSheet("""
                background: #3d3d3d;
                color: #88aaff;
                font-size: 9pt;
                font-style: italic;
                border: none;
            """)
            self.layout().addItem(quote_text)
        
        self.resize(270, 260)
        self.setStyleSheet(f"""
            QGraphicsWidget {{
                background: #2d2d2d;
                border: 2px solid {bg_color};
                border-radius: 10px;
            }}
        """)