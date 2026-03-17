import os
import argparse
from dotenv import load_dotenv
from pet_breed_recognize import PetBreedRecognize

app_env = os.getenv("APP_ENV", "development")
env_file = f".env.{app_env}"
print(f"✓ 正在加载环境配置：{env_file}")
load_dotenv(env_file)


def main():
    parser = argparse.ArgumentParser(description="犬种识别系统")
    parser.add_argument("--url", type=str, required=True, help="输入图片 URL 或路径")
    args = parser.parse_args()

    try:
        service = PetBreedRecognize()
        result = service.recognize(args.url)

        print("\n" + "="*70)
        print("🐕 宠物犬种识别结果：")
        print("="*70)
        print(f"类型：{result.type}")
        print(f"品种：{result.breed}")
        print(f"颜色：{result.color}")
        print(f"年龄：{result.age}")
        print(f"性别：{result.gender}")
        print(f"体型：{result.size}")
        print(f"毛发：{result.fur}")
        print(f"置信度：{result.confidence * 100:.2f}%")
        print(f"描述：{result.description}")
        print("="*70)

    except Exception as e:
        print(f"\n❌ 程序执行失败：{e}")


if __name__ == "__main__":
    main()
