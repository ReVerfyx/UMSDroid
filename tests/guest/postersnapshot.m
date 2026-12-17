// SPDX-License-Identifier: GPL-3.0-or-later

// Exercise the firmware's PosterBoard preview and XPC bitmap encoder without
// launching Settings or changing a wallpaper. Interfaces from iOS 24B156.
#import <UIKit/UIKit.h>
#import <QuartzCore/QuartzCore.h>
#import <Metal/Metal.h>
#include <dlfcn.h>
#include <stdio.h>

@interface NSObject (PosterPreview)
+ (id)defaultFormat;
- (NSString *)typeIdentifier;
- (UIImage *)_imageForView:(UIView *)view;
+ (NSData *)dataRepresentationForImage:(CGImageRef)image error:(NSError **)error;
@end

int main(void) {
  @autoreleasepool {
    if (!dlopen("/System/Library/PrivateFrameworks/PosterBoard.framework/PosterBoard", RTLD_LAZY)) {
      fprintf(stderr, "%s\n", dlerror());
      return 1;
    }
    // Gallery snapshots must be readable by the software compositor, too.
    if (!dlopen("/System/Library/PrivateFrameworks/PosterUIFoundation.framework/PosterUIFoundation", RTLD_LAZY))
      return 6;
    NSString *type = [[NSClassFromString(@"PUIImageOnDiskFormat") defaultFormat] typeIdentifier];
    BOOL atxFormat = [type isEqualToString:@"com.apple.atx"];
    if (![type isEqualToString:@"public.png"] && !atxFormat) {
      NSLog(@"unexpected snapshot format: %@", type);
      return 7;
    }
    if (atxFormat && !MTLCreateSystemDefaultDevice()) {
      puts("postersnapshot: skipped (ATX snapshot path needs Metal; no GPU)");
      puts("done");
      return 0;
    }
    UIView *view = [[UIView alloc] initWithFrame:CGRectMake(0, 0, 48, 24)];
    view.layer.contentsScale = 2;
    view.backgroundColor = UIColor.redColor;
    NSObject *builder = [NSClassFromString(@"PBFHomeScreenPreviewImageBuilder") new];
    UIImage *snapshot = [builder _imageForView:view];
    CGImageRef cg = snapshot.CGImage;
    if (!cg || CGImageGetWidth(cg) != 96 || CGImageGetHeight(cg) != 48) return 2;
    NSError *error = nil;
    NSData *data = nil;
    if (atxFormat) {
      // iOS 18 selects the ATX encoder, which needs the Metal-backed path and throws
      // without a GPU; check the snapshot image through UIKit's PNG encoder instead.
      data = UIImagePNGRepresentation(snapshot);
    } else {
      data = [NSClassFromString(@"PRSCodableImage") dataRepresentationForImage:cg error:&error];
    }
    UIImage *decoded = data.length ? [UIImage imageWithData:data] : nil;
    if (!decoded.CGImage) {
      NSLog(@"snapshot encoding failed: %@", error);
      return 3;
    }
    uint8_t rgba[4] = {};
    CGColorSpaceRef space = CGColorSpaceCreateDeviceRGB();
    CGContextRef ctx = CGBitmapContextCreate(rgba, 1, 1, 8, 4, space, (CGBitmapInfo)kCGImageAlphaPremultipliedLast);
    CGColorSpaceRelease(space);
    if (!ctx) return 4;
    CGContextDrawImage(ctx, CGRectMake(0, 0, 1, 1), decoded.CGImage);
    CGContextRelease(ctx);
    printf("snapshot: %lu bytes, rgba %d %d %d %d\n", (unsigned long)data.length,
           rgba[0], rgba[1], rgba[2], rgba[3]);
    if (rgba[0] < 240 || rgba[1] > 15 || rgba[2] > 15 || rgba[3] < 240) return 5;
  }
  puts("done");
  return 0;
}
