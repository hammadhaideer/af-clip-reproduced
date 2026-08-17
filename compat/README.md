# AF-CLIP compatibility layer

The AF-CLIP source tree is not redistributed in this package.

The original source archive used for the experiments recorded this revision identifier in its ZIP comment:

`bb7edec4128a76f29cb573cd3002538bf250b2fe`

After obtaining that AF-CLIP snapshot, apply the compatibility layer with:

```bash
bash third_party/afclip_compat/apply_afclip_compat.sh /path/to/AF-CLIP
```

The compatibility layer performs only the changes required by the released experiments:

1. pandas 3 compatibility in `util/utils.py`;
2. DAGM active-sample initialization in `dataset/dagm.py`;
3. registration of the six evaluated dataset loaders;
4. addition of the MVTec-LOCO evaluation loader.

The application utility verifies the exact upstream hashes before making any change, applies deterministic byte-level transformations, installs the added loader, and verifies all final hashes. It is safe to invoke repeatedly.
