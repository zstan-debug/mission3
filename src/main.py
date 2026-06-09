"""
主入口 — 机票代理截图 OCR Agent
"""
import sys
import json
import argparse
from pathlib import Path

# 将 src 目录加入路径
sys.path.insert(0, str(Path(__file__).parent))

from logger import setup_logger
from image_processor import ImageProcessor
from ocr_engine import OCREngine
from parser import InfoParser
from validator import Validator
from scheduler import BatchScheduler, process_single_image
from config import INPUT_DIR, OUTPUT_DIR

logger = setup_logger("ocr_agent")


def process_one(image_path: str):
    """处理单张图片并打印结果"""
    path = Path(image_path)
    if not path.exists():
        logger.error(f"图片不存在: {image_path}")
        return

    logger.info(f"处理单张图片: {path.name}")
    result = process_single_image(path)

    print("\n" + "=" * 50)
    print(f"图片:    {result['image_name']}")
    print(f"处理状态: {result['status']}")

    if result["status"] == "success":
        v = result["validation"]
        print(f"合规状态: {v['status']}")
        print(f"订单号:  {v['extracted_data']['order_number']}")
        print(f"价格:    {v['extracted_data']['price']}")
        print(f"航班号:  {v['extracted_data']['flight_number']}")
        print(f"出发日期: {v['extracted_data']['departure_date']}")
        if v["reasons"]:
            print(f"不合规原因: {', '.join(v['reasons'])}")
    else:
        print(f"失败原因: {result.get('error', '未知')}")

    print("=" * 50)


def process_batch(input_dir: str, parallel: bool = True):
    """批量处理目录下的所有图片"""
    dir_path = Path(input_dir)
    if not dir_path.exists():
        logger.error(f"目录不存在: {input_dir}")
        return

    logger.info(f"批量处理目录: {dir_path}")

    scheduler = BatchScheduler()
    results = scheduler.process_batch(dir_path, use_parallel=parallel)

    if not results:
        logger.warning("没有处理任何图片")
        return

    output_path = scheduler.save_results(results)

    # 打印统计摘要
    total = len(results)
    success = sum(1 for r in results if r["status"] == "success")
    valid = sum(1 for r in results if r.get("validation", {}).get("is_valid", False))

    print("\n" + "=" * 50)
    print("批量处理完成")
    print(f"  总数:   {total}")
    print(f"  成功:   {success}")
    print(f"  合规:   {valid}")
    print(f"  不合规: {success - valid}")
    print(f"  失败:   {total - success}")
    print(f"  结果文件: {output_path}")
    print("=" * 50)


def main():
    parser = argparse.ArgumentParser(
        description="机票代理截图 OCR Agent",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  单张处理:  python main.py --mode single --image input_images/ticket.png
  批量处理:  python main.py --mode batch --input input_images/
  批量(串行): python main.py --mode batch --input input_images/ --no-parallel
        """
    )

    parser.add_argument(
        "--mode",
        choices=["single", "batch"],
        required=True,
        help="处理模式: single(单张) 或 batch(批量)"
    )
    parser.add_argument("--image", type=str, help="单张模式下的图片路径")
    parser.add_argument(
        "--input",
        type=str,
        default=str(INPUT_DIR),
        help=f"批量模式下的输入目录 (默认: {INPUT_DIR})"
    )
    parser.add_argument(
        "--no-parallel",
        action="store_true",
        help="禁用并行处理（批量模式）"
    )

    args = parser.parse_args()

    if args.mode == "single":
        if not args.image:
            parser.error("单张模式需要提供 --image 参数")
        process_one(args.image)

    elif args.mode == "batch":
        process_batch(args.input, parallel=not args.no_parallel)


if __name__ == "__main__":
    main()
