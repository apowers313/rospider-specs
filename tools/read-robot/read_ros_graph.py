#!/usr/bin/env python3
"""Reads what the robot's ROS 2 programs offer right now and prints it as JSON: every node with
what it publishes, subscribes to, serves and calls; every topic with its type, the quality of
service of each end, its measured rate and size and its first message (long arrays cut short);
every service. It only listens: nothing is published and no service is called.

Runs inside the robot's container, with the robot's ROS environment loaded:

    python3 read_ros_graph.py [--seconds 8] > ros-graph.json
"""
import argparse
import json
import sys
import time

import rclpy
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, QoSProfile, ReliabilityPolicy
from rclpy.serialization import deserialize_message
from rosidl_runtime_py import message_to_ordereddict
from rosidl_runtime_py.utilities import get_message


def ends(infos):
    return [{'node': i.node_namespace.rstrip('/') + '/' + i.node_name, 'type': i.topic_type,
             'reliability': i.qos_profile.reliability.name, 'durability': i.qos_profile.durability.name,
             'history_depth': i.qos_profile.depth} for i in infos]


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    p.add_argument('--seconds', type=float, default=8.0, help='how long to listen for rates')
    args = p.parse_args()

    rclpy.init()
    node = Node('spec_graph_reader')
    time.sleep(4.0)  # let discovery find the other programs
    for _ in range(40):
        rclpy.spin_once(node, timeout_sec=0.05)

    nodes = []
    for name, namespace in sorted(node.get_node_names_and_namespaces()):
        entry = {'name': namespace.rstrip('/') + '/' + name}
        for key, read in (('publishes', node.get_publisher_names_and_types_by_node),
                          ('subscribes', node.get_subscriber_names_and_types_by_node),
                          ('serves', node.get_service_names_and_types_by_node),
                          ('calls', node.get_client_names_and_types_by_node)):
            try:
                entry[key] = [{'name': n, 'types': t} for n, t in sorted(read(name, namespace))]
            except Exception as error:  # a node that left between the two calls
                entry[key] = 'could not read: %s' % error
        nodes.append(entry)

    topics = {}
    for name, types in sorted(node.get_topic_names_and_types()):
        publishers = node.get_publishers_info_by_topic(name)
        entry = {'name': name, 'types': types, 'publishers': ends(publishers),
                 'subscribers': ends(node.get_subscriptions_info_by_topic(name)),
                 'messages': 0, 'bytes': 0, 'first_stamp': None, 'last_stamp': None, 'first_message': None}
        topics[name] = entry
        if not publishers or len(types) != 1:
            continue
        try:
            cls = get_message(types[0])
        except Exception as error:  # a type whose package is not built here
            entry['error'] = 'type not available: %s' % error
            continue
        latched = all(i.qos_profile.durability == DurabilityPolicy.TRANSIENT_LOCAL for i in publishers)
        qos = QoSProfile(depth=50, reliability=ReliabilityPolicy.BEST_EFFORT,
                         durability=DurabilityPolicy.TRANSIENT_LOCAL if latched else DurabilityPolicy.VOLATILE)

        def on_message(raw, entry=entry, cls=cls):
            now = time.time()
            entry['messages'] += 1
            entry['bytes'] += len(raw)
            entry['last_stamp'] = now
            if entry['first_stamp'] is None:
                entry['first_stamp'] = now
                try:
                    entry['first_message'] = message_to_ordereddict(deserialize_message(raw, cls), truncate_length=24)
                except Exception as error:
                    entry['first_message'] = 'could not decode: %s' % error

        node.create_subscription(cls, name, on_message, qos, raw=True)

    end = time.time() + args.seconds
    while time.time() < end:
        rclpy.spin_once(node, timeout_sec=0.05)

    for entry in topics.values():
        span = (entry['last_stamp'] or 0) - (entry['first_stamp'] or 0)
        entry['hz'] = round((entry['messages'] - 1) / span, 2) if entry['messages'] > 1 and span > 0 else None
        entry['mean_bytes'] = round(entry['bytes'] / entry['messages']) if entry['messages'] else None
        del entry['first_stamp'], entry['last_stamp']

    json.dump({'taken_at': time.strftime('%Y-%m-%d %H:%M:%S %z'), 'listened_seconds': args.seconds,
               'nodes': nodes,
               'services': [{'name': n, 'types': t} for n, t in sorted(node.get_service_names_and_types())],
               'topics': list(topics.values())}, sys.stdout, indent=1, default=str)
    print('%d nodes, %d topics' % (len(nodes), len(topics)), file=sys.stderr)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    sys.exit(main())
