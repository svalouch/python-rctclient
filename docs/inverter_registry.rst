
:wide_page: true

.. _registry:

########
Registry
########

This page lists all known OIDs for use with a device by RCT Power GmbH. With the protocol only specifying the length of
the OID as four bytes, it is an implementation detail of the particular application. This list here is bundled with the
application, as interfacing with vendor devices is its main use-case. If you were to implement your own application,
you'd simply define your own OIDs and use them instead of the bundled ones.

The registry as part of the library is a data structure that maintains a list of all known
:class:`~rctclient.registry.ObjectInfo`. It is implemented as :class:`~rctclient.registry.Registry`, please head to the
API documentation for means to query it for object ID information. As the registry is a heavy object, it is maintained
as an instance ``REGISTRY`` in the ``registry`` module and can be imported where needed.

The following list is a complete index of all the object IDs currently maintained by the registry for use with official
vendor devices.

Struct-type registers
=====================

Some object IDs return binary structures instead of scalar values. The following layouts were determined by
reverse-engineering and verified live against a *Power Storage 6.0* (BMS software ``5615``, 4 battery modules) using
the port 8899 protocol:

* ``battery.cells[N]``: 96 bytes, 24 records of 4 bytes each: temperature (uint8, °C), cell voltage (uint16
  little-endian, mV) and a status byte. Decoded by :func:`~rctclient.utils.decode_value` as ``BATTERY_MODULE_STATUS``.
  Verified against ``battery.min_cell_voltage`` / ``battery.max_cell_voltage`` (matches to 0.1 mV) and
  ``battery.temperature``.
* ``battery.cells_resist[N]``: 96 bytes, 24 records of 4 bytes each: per-cell internal resistance (uint16 big-endian,
  unit 1/256 mOhm) followed by 2 bytes of padding. Decoded as ``BATTERY_MODULE_RESISTANCE``. Format determined by
  `@sfudeus <https://github.com/sfudeus>`__ (branch ``cell_resist``).
* ``battery.cells_stat[N]``: 48 bytes, four records ``u_min``, ``u_max``, ``t_min`` and ``t_max``, each consisting of
  the cell index (uint32 little-endian, 0-based), a UNIX timestamp (uint32 little-endian) and the value (float32
  little-endian). Decoded as ``BATTERY_MODULE_STATISTICS``. Format determined by `@sfudeus
  <https://github.com/sfudeus>`__ (branch ``battery_data_decoding``); the values match the granular
  ``battery.cells_stat[N].*`` registers.
* ``bat_mng_struct.profile_pdc``, ``profile_pdc_max``, ``profile_load`` and ``profile_pext``: 192 bytes each,
  48 float32 little-endian values (``struct`` format ``<48f``), one Watt value per 30-minute slot of the day starting
  at 00:00. These are the device's internal estimates based on historic data, first described by `@SaxonWood
  <https://github.com/SaxonWood>`__ in `#49 <https://github.com/svalouch/python-rctclient/issues/49>`__. No decoder is
  implemented for these yet.

.. the following tables are generated from the registry in registry.py using generate_registry.py

acc_conv
========

.. csv-table::
   :header-rows: 1
   :widths: 10, 5, 5, 5, 15, 40
   :file: objectgroup_acc_conv.csv

adc
===

.. csv-table::
   :header-rows: 1
   :widths: 10, 5, 5, 5, 15, 40
   :file: objectgroup_adc.csv

bat_mng_struct
==============

.. csv-table::
   :header-rows: 1
   :widths: 10, 5, 5, 5, 15, 40
   :file: objectgroup_bat_mng_struct.csv

battery
=======

.. csv-table::
   :header-rows: 1
   :widths: 10, 5, 5, 5, 15, 40
   :file: objectgroup_battery.csv

battery_placeholder
===================

This appears to be used for a second battery tower.

.. csv-table::
   :header-rows: 1
   :widths: 10, 5, 5, 5, 15, 40
   :file: objectgroup_battery_placeholder.csv

buf_v_control
=============

.. csv-table::
   :header-rows: 1
   :widths: 10, 5, 5, 5, 15, 40
   :file: objectgroup_buf_v_control.csv

can_bus
=======

.. csv-table::
   :header-rows: 1
   :widths: 10, 5, 5, 5, 15, 40
   :file: objectgroup_can_bus.csv

cs_map
======

.. csv-table::
   :header-rows: 1
   :widths: 10, 5, 5, 5, 15, 40
   :file: objectgroup_cs_map.csv

cs_neg
======

.. csv-table::
   :header-rows: 1
   :widths: 10, 5, 5, 5, 15, 40
   :file: objectgroup_cs_neg.csv

db
==

.. csv-table::
   :header-rows: 1
   :widths: 10, 5, 5, 5, 15, 40
   :file: objectgroup_db.csv

dc_conv
=======

.. csv-table::
   :header-rows: 1
   :widths: 10, 5, 5, 5, 15, 40
   :file: objectgroup_dc_conv.csv

display_struct
==============

.. csv-table::
   :header-rows: 1
   :widths: 10, 5, 5, 5, 15, 40
   :file: objectgroup_display_struct.csv

energy
======

.. csv-table::
   :header-rows: 1
   :widths: 10, 5, 5, 5, 15, 40
   :file: objectgroup_energy.csv

fault
=====

.. csv-table::
   :header-rows: 1
   :widths: 10, 5, 5, 5, 15, 40
   :file: objectgroup_fault.csv

flash_param
===========

.. csv-table::
   :header-rows: 1
   :widths: 10, 5, 5, 5, 15, 40
   :file: objectgroup_flash_param.csv

flash_rtc
=========
.. csv-table::
   :header-rows: 1
   :widths: 10, 5, 5, 5, 15, 40
   :file: objectgroup_flash_rtc.csv

grid_lt
=======

.. csv-table::
   :header-rows: 1
   :widths: 10, 5, 5, 5, 15, 40
   :file: objectgroup_grid_lt.csv

grid_mon
========

.. csv-table::
   :header-rows: 1
   :widths: 10, 5, 5, 5, 15, 40
   :file: objectgroup_grid_mon.csv

g_sync
======

.. csv-table::
   :header-rows: 1
   :widths: 10, 5, 5, 5, 15, 40
   :file: objectgroup_g_sync.csv

hw_test
=======

.. csv-table::
   :header-rows: 1
   :widths: 10, 5, 5, 5, 15, 40
   :file: objectgroup_hw_test.csv

io_board
========

.. csv-table::
   :header-rows: 1
   :widths: 10, 5, 5, 5, 15, 40
   :file: objectgroup_io_board.csv

iso_struct
==========

.. csv-table::
   :header-rows: 1
   :widths: 10, 5, 5, 5, 15, 40
   :file: objectgroup_iso_struct.csv

line_mon
========

.. csv-table::
   :header-rows: 1
   :widths: 10, 5, 5, 5, 15, 40
   :file: objectgroup_line_mon.csv

logger
======
The `logger` group contains time series data and the event log. These are special, compound data structures that
require a bit of work to parse. They generally work by writing the timestamp of the newest element of interest to them
and respond with the entries or events **older** than that time stamp. For more details, take a look at the
:ref:`protocol-event-table` and :ref:`protocol-timeseries` pages.

.. csv-table::
   :header-rows: 1
   :widths: 10, 5, 5, 5, 15, 40
   :file: objectgroup_logger.csv

modbus
======

.. csv-table::
   :header-rows: 1
   :widths: 10, 5, 5, 5, 15, 40
   :file: objectgroup_modbus.csv

net
===

.. csv-table::
   :header-rows: 1
   :widths: 10, 5, 5, 5, 15, 40
   :file: objectgroup_net.csv

nsm
===

.. csv-table::
   :header-rows: 1
   :widths: 10, 5, 5, 5, 15, 40
   :file: objectgroup_nsm.csv

others
======

.. csv-table::
   :header-rows: 1
   :widths: 10, 5, 5, 5, 15, 40
   :file: objectgroup_others.csv

partition
=========

.. csv-table::
   :header-rows: 1
   :widths: 10, 5, 5, 5, 15, 40
   :file: objectgroup_partition.csv

power_mng
=========

.. csv-table::
   :header-rows: 1
   :widths: 10, 5, 5, 5, 15, 40
   :file: objectgroup_power_mng.csv

p_rec
=====

.. csv-table::
   :header-rows: 1
   :widths: 10, 5, 5, 5, 15, 40
   :file: objectgroup_p_rec.csv

prim_sm
=======

.. csv-table::
   :header-rows: 1
   :widths: 10, 5, 5, 5, 15, 40
   :file: objectgroup_prim_sm.csv

rb485
=====

.. csv-table::
   :header-rows: 1
   :widths: 10, 5, 5, 5, 15, 40
   :file: objectgroup_rb485.csv

switch_on_cond
==============

.. csv-table::
   :header-rows: 1
   :widths: 10, 5, 5, 5, 15, 40
   :file: objectgroup_switch_on_cond.csv

temperature
===========

.. csv-table::
   :header-rows: 1
   :widths: 10, 5, 5, 5, 15, 40
   :file: objectgroup_temperature.csv

wifi
====

.. csv-table::
   :header-rows: 1
   :widths: 10, 5, 5, 5, 15, 40
   :file: objectgroup_wifi.csv
