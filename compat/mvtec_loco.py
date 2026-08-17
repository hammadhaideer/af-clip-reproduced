"""dataset"""
import os
import numpy as np
from torch.utils.data import Dataset
from PIL import Image
import glob
import json

class MVTecLOCODataset(Dataset):
    def __init__(self, root, train=True, category=None, fewshot=0, transform=None, gt_target_transform=None):
        super(MVTecLOCODataset, self).__init__()
        self.categories = ['breakfast_box', 'juice_bottle', 'pushpins', 'screw_bag', 'splicing_connectors']
        self.train = train
        self.category = category
        self.fewshot = fewshot
        self.root = os.path.join(root, 'mvtec_loco')
        self.transform = transform
        self.gt_target_transform = gt_target_transform
        self.preprocess()
        self.update(self.category)
        assert len(self.cur_img_paths) == len(self.cur_img_labels)
        assert len(self.cur_img_paths) == len(self.cur_img_categories)
        assert len(self.cur_img_paths) == len(self.cur_gt_paths)
        self.dataset_name = "mvtec_loco"

    def preprocess(self):
        self.img_paths = {'train': {cat: [] for cat in self.categories}, 'test': {cat: [] for cat in self.categories}}
        self.gt_paths = {'train': {cat: [] for cat in self.categories}, 'test': {cat: [] for cat in self.categories}}
        self.labels = {'train': {cat: [] for cat in self.categories}, 'test': {cat: [] for cat in self.categories}}

        for phase in ['train', 'test']:
            for cat in self.categories:
                img_dir = os.path.join(self.root, cat)
                if phase == 'train':
                    img_paths = glob.glob(os.path.join(img_dir, phase, 'good') + "/*.png")
                    self.img_paths[phase][cat].extend(img_paths)
                    self.gt_paths[phase][cat].extend([None] * len(img_paths))
                    self.labels[phase][cat].extend([0] * len(img_paths))
                else:
                    # Test has good, logical_anomalies, structural_anomalies
                    for defect_type in ['good', 'logical_anomalies', 'structural_anomalies']:
                        if defect_type == 'good':
                            img_paths = glob.glob(os.path.join(img_dir, phase, defect_type) + "/*.png")
                            self.img_paths[phase][cat].extend(img_paths)
                            self.gt_paths[phase][cat].extend([None] * len(img_paths))
                            self.labels[phase][cat].extend([0] * len(img_paths))
                        else:
                            img_paths = glob.glob(os.path.join(img_dir, phase, defect_type) + "/*.png")
                            img_paths.sort()
                            for img_path in img_paths:
                                img_name = os.path.splitext(os.path.basename(img_path))[0]
                                # MVTec LOCO gt structure: ground_truth/defect_type/img_name/000.png
                                gt_path = os.path.join(img_dir, 'ground_truth', defect_type, img_name, '000.png')
                                if not os.path.exists(gt_path):
                                    gt_path = None
                                self.img_paths[phase][cat].append(img_path)
                                self.gt_paths[phase][cat].append(gt_path)
                                self.labels[phase][cat].append(1)

    def update(self, category=None):
        self.category = category
        self.cur_img_paths, self.cur_gt_paths, self.cur_img_labels, self.cur_img_categories = [], [], [], []
        if self.train:
            phase = 'train'
        else:
            phase = 'test'
        if self.category is not None:
            self.cur_img_paths = self.img_paths[phase][self.category]
            self.cur_gt_paths = self.gt_paths[phase][self.category]
            self.cur_img_labels = self.labels[phase][self.category]
            self.cur_img_categories = [self.category] * len(self.cur_img_paths)
        else:
            for cat in self.categories:
                self.cur_img_paths.extend(self.img_paths[phase][cat])
                self.cur_gt_paths.extend(self.gt_paths[phase][cat])
                self.cur_img_labels.extend(self.labels[phase][cat])
                self.cur_img_categories.extend([cat] * len(self.img_paths[phase][cat]))

        if self.train and self.fewshot != 0:
            randidx = np.random.choice(len(self.cur_img_paths), size=self.fewshot, replace=False)
            self.cur_img_paths = [self.cur_img_paths[idx] for idx in randidx]
            self.cur_gt_paths = [self.cur_gt_paths[idx] for idx in randidx]
            self.cur_img_labels = [self.cur_img_labels[idx] for idx in randidx]
            self.cur_img_categories = [self.cur_img_categories[idx] for idx in randidx]

    def __len__(self):
        return len(self.cur_img_paths)

    def __getitem__(self, idx):
        category = self.cur_img_categories[idx]
        img_path = self.cur_img_paths[idx]
        label = self.cur_img_labels[idx]
        img = Image.open(img_path).convert('RGB')
        if self.cur_gt_paths[idx] is not None:
            gt = np.array(Image.open(self.cur_gt_paths[idx]))
        else:
            gt = np.zeros((img.size[1], img.size[0]), dtype=np.uint8)
        gt = Image.fromarray(gt)
        if self.transform is not None:
            img = self.transform(img)
        if self.gt_target_transform is not None:
            gt = self.gt_target_transform(gt)
        return img, label, gt, category, img_path
